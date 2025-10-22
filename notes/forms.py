from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from .models import Note, NoteLabel, NoteLabelMapping
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, ButtonHolder, Submit, Field, Div, HTML
from crispy_bootstrap5 import bootstrap5

User = get_user_model()


class NoteForm(forms.ModelForm):
    """
    Form for creating and updating notes.
    """
    class Meta:
        model = Note
        fields = ['title', 'content', 'status', 'is_pinned']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10, 'data-markdown-editor': True}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
        help_texts = {
            'title': _('A clear and descriptive title for your note'),
            'content': _('Write your note here. Supports Markdown formatting.'),
            'status': _('Draft: Only you can see this note. Published: Visible to anyone with the link.'),
            'is_pinned': _('Pin this note to the top of your notes list'),
        }
    
    labels = forms.ModelMultipleChoiceField(
        queryset=NoteLabel.objects.none(),  # Will be set in __init__
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text=_('Categorize your note with labels')
    )
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Set the queryset for labels to only include the user's labels
        if self.user and self.user.is_authenticated:
            self.fields['labels'].queryset = NoteLabel.objects.all()
        else:
            self.fields['labels'].queryset = NoteLabel.objects.none()
        
        # Set initial values for labels if editing an existing note
        if self.instance and self.instance.pk:
            self.fields['labels'].initial = [mapping.label_id for mapping in self.instance.label_mappings.all()]
        
        # Initialize crispy-forms helper
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'needs-validation'
        self.helper.attrs = {
            'novalidate': True,
            'data_notes_target': 'form',
        }
        
        # Define form layout
        self.helper.layout = Layout(
            Fieldset(
                _('Note Details'),
                Field('title', placeholder=_('Enter a title for your note')),
                Field('content', placeholder=_('Start writing your note here...')),
                css_class='mb-4'
            ),
            
            Fieldset(
                _('Settings'),
                Div(
                    Div('status', css_class='col-md-6'),
                    Div('is_pinned', css_class='col-md-6'),
                    css_class='row'
                ),
                css_class='mb-4'
            ),
            
            Fieldset(
                _('Labels'),
                'labels',
                css_class='mb-4'
            ),
            
            ButtonHolder(
                Submit('submit', _('Save Note'), css_class='btn-primary'),
                HTML('<a href="{% if object %}{% url \'notes:detail\' object.pk %}{% else %}{% url \'notes:list\' %}{% endif %}" class="btn btn-outline-secondary">Cancel</a>'),
                css_class='d-flex justify-content-between align-items-center'
            )
        )
    
    def save(self, commit=True):
        """
        Save the note and handle label associations.
        """
        note = super().save(commit=False)
        
        # Set the user if this is a new note
        if not note.pk:
            note.user = self.user
        
        if commit:
            note.save()
            
            # Update labels through the mapping
            if 'labels' in self.cleaned_data:
                # Get current label mappings
                current_mappings = set(note.label_mappings.values_list('label', flat=True))
                selected_labels = set(label.id for label in self.cleaned_data['labels'])
                
                # Remove deselected labels
                for label_id in (current_mappings - selected_labels):
                    note.label_mappings.filter(label_id=label_id).delete()
                
                # Add new labels
                for label_id in (selected_labels - current_mappings):
                    NoteLabelMapping.objects.create(note=note, label_id=label_id)
        
        return note


class NoteLabelForm(forms.ModelForm):
    """
    Form for creating and updating note labels.
    """
    class Meta:
        model = NoteLabel
        fields = ['name', 'color']
        widgets = {
            'color': forms.TextInput(attrs={'type': 'color'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Initialize crispy-forms helper
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'needs-validation'
        self.helper.attrs = {'novalidate': True}
        
        # Define form layout
        self.helper.layout = Layout(
            Fieldset(
                _('Label Details'),
                'name',
                'color',
                css_class='mb-4'
            ),
            
            ButtonHolder(
                Submit('submit', _('Save Label'), css_class='btn-primary'),
                HTML('<a href="{% url \'notes:label_list\' %}" class="btn btn-outline-secondary">Cancel</a>'),
                css_class='d-flex justify-content-between align-items-center'
            )
        )
    
    def clean_name(self):
        """Ensure label name is unique (case-insensitive)."""
        name = self.cleaned_data.get('name')
        if name:
            qs = NoteLabel.objects.filter(name__iexact=name)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(_('A label with this name already exists.'))
        return name
