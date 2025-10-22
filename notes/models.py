from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Note(models.Model):
    """
    Model representing a user's note.
    """
    # Status choices for notes
    STATUS_CHOICES = (
        ('draft', _('Draft')),
        ('published', _('Published')),
        ('archived', _('Archived')),
    )
    
    # Required fields
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name=_('user')
    )
    title = models.CharField(
        _('title'),
        max_length=200,
        help_text=_('Enter a title for your note')
    )
    content = models.TextField(
        _('content'),
        help_text=_('Write your note here')
    )
    slug = models.SlugField(
        _('slug'),
        max_length=250,
        unique_for_date='created_at',
        blank=True
    )
    
    # Optional fields
    status = models.CharField(
        _('status'),
        max_length=10,
        choices=STATUS_CHOICES,
        default='draft',
        help_text=_('Note status')
    )
    is_pinned = models.BooleanField(
        _('pinned'),
        default=False,
        help_text=_('Pin this note to the top')
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    published_at = models.DateTimeField(
        _('published at'),
        null=True,
        blank=True
    )
    
    class Meta:
        ordering = ('-is_pinned', '-updated_at')
        verbose_name = _('note')
        verbose_name_plural = _('notes')
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # Generate slug from title if not provided
        if not self.slug:
            self.slug = slugify(self.title)
        
        # Set published_at when status changes to 'published'
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """Returns the URL to access a detail record for this note."""
        return reverse('notes:detail', args=[
            self.created_at.year,
            self.created_at.month,
            self.created_at.day,
            self.slug
        ])
    
    @property
    def is_published(self):
        """Check if the note is published."""
        return self.status == 'published' and self.published_at is not None
    
    @property
    def excerpt(self):
        """Return a shortened version of the content for preview."""
        return self.content[:200] + '...' if len(self.content) > 200 else self.content
    
    @property
    def word_count(self):
        """Return the approximate word count of the note."""
        return len(self.content.split())
    
    @property
    def reading_time(self):
        """Return the estimated reading time in minutes."""
        words_per_minute = 200  # Average reading speed
        return max(1, round(self.word_count / words_per_minute))


class NoteLabel(models.Model):
    """
    Model for categorizing notes with labels/tags.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='note_labels',
        verbose_name=_('user')
    )
    name = models.CharField(_('name'), max_length=50)
    slug = models.SlugField(_('slug'))
    color = models.CharField(
        _('color'),
        max_length=7,
        default='#6c757d',  # Bootstrap's default gray
        help_text=_('Hex color code (e.g., #007bff for blue)')
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    
    class Meta:
        ordering = ('name',)
        verbose_name = _('label')
        verbose_name_plural = _('labels')
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class NoteLabelMapping(models.Model):
    """
    Many-to-many relationship between Note and NoteLabel with additional fields.
    """
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='label_mappings',
        verbose_name=_('note')
    )
    label = models.ForeignKey(
        NoteLabel,
        on_delete=models.CASCADE,
        related_name='note_mappings',
        verbose_name=_('label')
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    
    class Meta:
        unique_together = ('note', 'label')
        verbose_name = _('note label mapping')
        verbose_name_plural = _('note label mappings')
    
    def __str__(self):
        return f"{self.note.title} - {self.label.name}"
