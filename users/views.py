from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from .forms import UserRegisterForm, UserLoginForm, ProfileUpdateForm
from .models import Profile


def register_view(request):
    """
    View for user registration.
    """
    if request.user.is_authenticated:
        return redirect('notes:list')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('Account created successfully!'))
            return redirect('notes:list')
    else:
        form = UserRegisterForm()
    
    context = {
        'form': form,
        'title': _('Register')
    }
    return render(request, 'users/register.html', context)


def login_view(request):
    """
    View for user login.
    """
    if request.user.is_authenticated:
        return redirect('notes:list')

    if request.method == 'POST':
        # Use email or username for login
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, _('Welcome back, %(username)s!') % {'username': user.username})
            
            # Redirect to next page if provided
            next_page = request.GET.get('next')
            return redirect(next_page) if next_page else redirect('notes:list')
    else:
        form = UserLoginForm()
    
    context = {
        'form': form,
        'title': _('Login')
    }
    return render(request, 'users/login.html', context)


def logout_view(request):
    """
    View for user logout.
    """
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, _('You have been logged out successfully.'))
    return redirect('users:login')


@login_required
@login_required
def delete_account(request):
    """
    View for deleting the user's account.
    """
    if request.method == 'POST':
        # Verify password
        password = request.POST.get('password')
        user = authenticate(username=request.user.username, password=password)
        
        if user is not None:
            # Logout the user before deleting the account
            logout(request)
            # Delete the user
            user.delete()
            messages.success(request, _('Your account has been successfully deleted.'))
            return redirect('notes:list')
        else:
            messages.error(request, _('Incorrect password. Please try again.'))
            return redirect('users:profile')
    
    # If not a POST request, redirect to profile
    return redirect('users:profile')


def profile_view(request):
    """
    View for user profile display and update.
    """
    profile = get_object_or_404(Profile, user=request.user)
    
    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST, 
            request.FILES, 
            instance=profile
        )
        
        if form.is_valid():
            form.save()
            messages.success(request, _('Your profile has been updated!'))
            return redirect('users:profile')
    else:
        form = ProfileUpdateForm(instance=profile)
    
    context = {
        'form': form,
        'title': _('Profile'),
        'profile': profile
    }
    return render(request, 'users/profile.html', context)
