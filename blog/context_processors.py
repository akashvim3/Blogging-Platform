from .models import Category, Post
from django.db.models import Count, Q


def blog_context(request):
    """Add blog-wide context variables"""
    categories = Category.objects.annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    ).filter(post_count__gt=0)[:10]

    recent_posts = Post.objects.filter(status='published').order_by('-created_at')[:5]

    return {
        'categories': categories,
        'recent_posts': recent_posts,
    }
