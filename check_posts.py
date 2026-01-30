#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myblog.settings')
django.setup()

from blog.models import Post, Category
from django.contrib.auth.models import User

print("\n" + "="*50)
print("BLOG STATISTICS")
print("="*50)
print(f"Total posts: {Post.objects.count()}")
print(f"Total categories: {Category.objects.count()}")
print(f"Published posts: {Post.objects.filter(status='published').count()}")
print(f"Draft posts: {Post.objects.filter(status='draft').count()}")
print(f"Total authors: {User.objects.count()}")
print("="*50)
print("\nBlog is ready to use!")
print("Admin credentials: admin / admin123")
print("="*50 + "\n")
