from django.urls import path
from django.views.generic import RedirectView
from django.contrib.auth.decorators import login_required
from . import views

app_name = 'notes'

urlpatterns = [
    # Dashboard and home
    path('', login_required(views.DashboardView.as_view()), name='dashboard'),
    
    # Notes
    path('notes/', login_required(views.NoteListView.as_view()), name='list'),
    path('notes/<int:pk>/toggle-pin/', login_required(views.toggle_pin), name='toggle_pin'),
    path('notes/create/', login_required(views.NoteCreateView.as_view()), name='create'),
    path('notes/<int:pk>/', login_required(views.NoteDetailView.as_view()), name='detail'),
    path('notes/<int:pk>/update/', login_required(views.NoteUpdateView.as_view()), name='update'),
    path('notes/<int:pk>/delete/', login_required(views.NoteDeleteView.as_view()), name='delete'),
    
    # Labels
    path('labels/', login_required(views.NoteLabelListView.as_view()), name='label_list'),
    path('labels/create/', login_required(views.NoteLabelCreateView.as_view()), name='label_create'),
    path('labels/<int:pk>/update/', login_required(views.NoteLabelUpdateView.as_view()), name='label_update'),
    path('labels/<int:pk>/delete/', login_required(views.NoteLabelDeleteView.as_view()), name='label_delete'),
    
    # Redirect old URLs to new ones
    path('', RedirectView.as_view(pattern_name='notes:dashboard', permanent=False)),
]
