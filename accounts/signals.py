from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile
import os

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Create or update user profile when user is saved"""
    if created:
        Profile.objects.get_or_create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()

@receiver(pre_delete, sender=Profile)
def delete_profile_avatar(sender, instance, **kwargs):
    """Delete avatar when profile is deleted"""
    if instance.avatar and instance.avatar.name != 'avatars/default.png':
        if os.path.isfile(instance.avatar.path):
            os.remove(instance.avatar.path)

