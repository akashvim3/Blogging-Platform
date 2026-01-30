from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone
from .models import Post, Category
import json


@require_http_methods(["GET"])
def search_suggestions(request):
    query = request.GET.get('q', '').strip()
    suggestions = []

    if len(query) >= 2:
        # Get post titles that match the query
        posts = Post.objects.filter(
            Q(title__icontains=query) & Q(status='published')
        ).values_list('title', flat=True)[:5]

        # Get category names that match the query
        categories = Category.objects.filter(
            name__icontains=query
        ).values_list('name', flat=True)[:3]

        suggestions = list(posts) + [f"Category: {cat}" for cat in categories]

    return JsonResponse({
        'suggestions': suggestions,
        'query': query
    })


@require_http_methods(["GET"])
def post_stats(request, slug):
    post = get_object_or_404(Post, slug=slug, status='published')

    return JsonResponse({
        'views': post.views,
        'comments': post.comments.filter(approved=True).count(),
        'reading_time': post.get_reading_time(),
        'word_count': len(post.content.split())
    })


@login_required
@require_http_methods(["POST"])
def auto_save_post(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            # Get post ID and content from request
            post_id = data.get('post_id')
            title = data.get('title')
            content = data.get('content')
            
            if post_id:
                # Update existing post
                post = get_object_or_404(Post, id=post_id, author=request.user)
                post.title = title
                post.content = content
                post.save(update_fields=['title', 'content', 'updated_at'])
            else:
                # Create draft post
                post = Post.objects.create(
                    title=title,
                    content=content,
                    author=request.user,
                    status='draft'
                )
            
            return JsonResponse({
                'success': True, 
                'timestamp': timezone.now().isoformat(),
                'post_id': post.id
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request'})


@require_http_methods(["GET"])
def trending_tags(request):
    from taggit.models import Tag
    from django.db.models import Count

    trending_tags = Tag.objects.annotate(
        post_count=Count('taggit_taggeditem_items')
    ).filter(post_count__gt=0).order_by('-post_count')[:10]

    tags_data = [
        {
            'name': tag.name,
            'slug': tag.slug,
            'post_count': tag.post_count,
            'url': f'/tag/{tag.slug}/'
        }
        for tag in trending_tags
    ]

    return JsonResponse({'tags': tags_data})


@require_http_methods(["GET"])
def category_posts_count(request):
    categories = Category.objects.annotate(
        published_count=Count('posts', filter=Q(posts__status='published'))
    ).filter(published_count__gt=0)

    data = {
        cat.slug: {
            'name': cat.name,
            'count': cat.published_count,
            'url': cat.get_absolute_url()
        }
        for cat in categories
    }

    return JsonResponse({'categories': data})
