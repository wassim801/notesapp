from django.shortcuts import render, redirect, get_object_or_404, HttpResponseRedirect
from django.urls import reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .models import Note, NoteLabel, NoteLabelMapping
from .forms import NoteForm, NoteLabelForm


class NoteListView(LoginRequiredMixin, ListView):
    """
    View for listing all notes for the logged-in user.
    """
    model = Note
    template_name = 'notes/note_list.html'
    context_object_name = 'notes'
    paginate_by = 10
    
    def get_queryset(self):
        """Return only the notes belonging to the current user."""
        queryset = Note.objects.filter(user=self.request.user).order_by('-updated_at')
        
        # Filter by search query
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query)
            )
        
        # Filter by label
        label_id = self.request.GET.get('label')
        if label_id:
            try:
                label = NoteLabel.objects.get(id=label_id, user=self.request.user)
                queryset = queryset.filter(labels=label)
            except NoteLabel.DoesNotExist:
                pass
        
        # Filter by status
        status = self.request.GET.get('status')
        if status in [choice[0] for choice in Note.STATUS_CHOICES]:
            queryset = queryset.filter(status=status)
        
        # Filter by pinned status
        is_pinned = self.request.GET.get('pinned')
        if is_pinned == 'true':
            queryset = queryset.filter(is_pinned=True)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        """Add additional context data to the template."""
        context = super().get_context_data(**kwargs)
        context['labels'] = NoteLabel.objects.filter(user=self.request.user)
        context['status_choices'] = Note.STATUS_CHOICES
        context['current_status'] = self.request.GET.get('status', '')
        context['current_label'] = self.request.GET.get('label', '')
        context['current_query'] = self.request.GET.get('q', '')
        context['is_pinned_filter'] = self.request.GET.get('pinned', '') == 'true'
        return context


class NoteDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """
    View for displaying a single note.
    """
    model = Note
    template_name = 'notes/note_detail.html'
    context_object_name = 'note'
    
    def test_func(self):
        """Only allow the note owner to view the note."""
        note = self.get_object()
        return note.user == self.request.user


class NoteCreateView(LoginRequiredMixin, CreateView):
    """
    View for creating a new note.
    """
    model = Note
    form_class = NoteForm
    template_name = 'notes/note_form.html'
    
    def form_valid(self, form):
        """Set the current user as the note author."""
        form.instance.user = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, _('Note created successfully!'))
        return response
    
    def get_form_kwargs(self):
        """Pass the current user to the form."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def get_success_url(self):
        """Redirect to the note detail view after creation."""
        return reverse_lazy('notes:detail', kwargs={'pk': self.object.pk})


class NoteUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View for updating an existing note.
    """
    model = Note
    form_class = NoteForm
    template_name = 'notes/note_form.html'
    
    def form_valid(self, form):
        """Display success message on successful update."""
        response = super().form_valid(form)
        messages.success(self.request, _('Note updated successfully!'))
        return response
    
    def test_func(self):
        """Only allow the note owner to update the note."""
        note = self.get_object()
        return note.user == self.request.user
    
    def get_form_kwargs(self):
        """Pass the current user to the form."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def get_success_url(self):
        """Redirect to the note detail view after update."""
        return reverse_lazy('notes:detail', kwargs={'pk': self.object.pk})


class NoteDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View for deleting a note.
    """
    model = Note
    template_name = 'notes/note_confirm_delete.html'
    success_url = reverse_lazy('notes:list')
    
    def test_func(self):
        """Only allow the note owner to delete the note."""
        note = self.get_object()
        return note.user == self.request.user
    
    def delete(self, request, *args, **kwargs):
        """Display success message after deletion."""
        messages.success(request, _('Note deleted successfully!'))
        return super().delete(request, *args, **kwargs)


class NoteLabelListView(LoginRequiredMixin, ListView):
    """
    View for listing all note labels.
    """
    model = NoteLabel
    template_name = 'notes/label_list.html'
    context_object_name = 'labels'
    
    def get_queryset(self):
        """Return only the labels belonging to the current user."""
        return NoteLabel.objects.filter(user=self.request.user).order_by('name')


class NoteLabelCreateView(LoginRequiredMixin, CreateView):
    """
    View for creating a new note label.
    """
    model = NoteLabel
    form_class = NoteLabelForm
    template_name = 'notes/label_form.html'
    success_url = reverse_lazy('notes:label_list')
    
    def form_valid(self, form):
        """Set the current user as the label owner."""
        form.instance.user = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, _('Label created successfully!'))
        return response


class NoteLabelUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View for updating an existing note label.
    """
    model = NoteLabel
    form_class = NoteLabelForm
    template_name = 'notes/label_form.html'
    success_url = reverse_lazy('notes:label_list')
    
    def test_func(self):
        """Only allow the label owner to update the label."""
        label = self.get_object()
        return label.user == self.request.user
    
    def form_valid(self, form):
        """Display success message on successful update."""
        response = super().form_valid(form)
        messages.success(self.request, _('Label updated successfully!'))
        return response


class NoteLabelDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View for deleting a note label.
    """
    model = NoteLabel
    template_name = 'notes/label_confirm_delete.html'
    success_url = reverse_lazy('notes:label_list')
    
    def test_func(self):
        """Only allow the label owner to delete the label."""
        label = self.get_object()
        return label.user == self.request.user
    
    def delete(self, request, *args, **kwargs):
        """Display success message after deletion."""
        messages.success(request, _('Label deleted successfully!'))
        return super().delete(request, *args, **kwargs)


@login_required
def toggle_pin(request, pk):
    """
    Toggle the pinned status of a note.
    """
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_pinned = not note.is_pinned
    note.save()
    
    # Return to the previous page or dashboard
    next_url = request.META.get('HTTP_REFERER', reverse('notes:dashboard'))
    return HttpResponseRedirect(next_url)


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    View for the user dashboard.
    """
    template_name = 'notes/dashboard.html'
    
    def get_context_data(self, **kwargs):
        """Add user-specific data to the template context."""
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get recent notes
        context['recent_notes'] = Note.objects.filter(user=user).order_by('-updated_at')[:5]
        
        # Get note statistics
        context['total_notes'] = Note.objects.filter(user=user).count()
        context['pinned_notes'] = Note.objects.filter(user=user, is_pinned=True).count()
        
        # Get notes by status
        context['notes_by_status'] = {
            'draft': Note.objects.filter(user=user, status='draft').count(),
            'published': Note.objects.filter(user=user, status='published').count(),
            'archived': Note.objects.filter(user=user, status='archived').count(),
        }
        
        # Get recent labels
        context['recent_labels'] = NoteLabel.objects.filter(user=user).order_by('-created_at')[:5]
        
        return context
