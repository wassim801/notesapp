"""
URL configuration for notesproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Admin site
    path('admin/', admin.site.urls),
    
    # User authentication
    path('accounts/', include('users.urls', namespace='users')),
    
    # Notes app
    path('', include('notes.urls', namespace='notes')),
    
    # Favicon redirect (add favicon.ico to your static files)
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico', permanent=True)),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Add Django site authentication URLs for login, logout, password management
urlpatterns += [
    path('accounts/', include('django.contrib.auth.urls')),
]
