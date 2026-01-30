from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import Post, Category
import os

@receiver(post_save, sender=Post)
def clear_cache_on_post_save(sender, instance, **kwargs):
    """Clear cache when a post is saved"""
    cache.clear()

@receiver(post_save, sender=Category)
def clear_cache_on_category_save(sender, instance, **kwargs):
    """Clear cache when a category is saved"""
    cache.clear()

@receiver(pre_delete, sender=Post)
def delete_post_images(sender, instance, **kwargs):
    """Delete associated images when post is deleted"""
    if instance.featured_image:
        if os.path.isfile(instance.featured_image.path):
            os.remove(instance.featured_image.path)
