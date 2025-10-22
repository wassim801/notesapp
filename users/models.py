from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import os
from django.conf import settings


def user_profile_pic_path(instance, filename):
    # File will be uploaded to MEDIA_ROOT/users/<username>/profile_pics/<filename>
    return f'users/{instance.user.username}/profile_pics/{filename}'


class Profile(models.Model):
    """
    Profile model that extends the default User model with additional fields.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True, help_text='Tell us about yourself...')
    profile_pic = models.ImageField(upload_to=user_profile_pic_path, blank=True, null=True, 
                                  help_text='Upload a profile picture')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username}\'s Profile'

    @property
    def profile_pic_url(self):
        """
        Returns the URL of the profile picture or a default image if none is uploaded.
        """
        if self.profile_pic and hasattr(self.profile_pic, 'url'):
            return self.profile_pic.url
        return f"{settings.STATIC_URL}img/default-avatar.png"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Signal to create or update the user profile when a User instance is saved.
    """
    if created:
        Profile.objects.create(user=instance)
    # Ensure the profile is saved when the user is saved
    instance.profile.save()
