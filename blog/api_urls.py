from django.urls import path
from . import api_views

app_name = 'blog_api'

urlpatterns = [
    path('search-suggestions/', api_views.search_suggestions, name='search_suggestions'),
    path('post/<slug:slug>/stats/', api_views.post_stats, name='post_stats'),
    path('auto-save/', api_views.auto_save_post, name='auto_save_post'),
    path('trending-tags/', api_views.trending_tags, name='trending_tags'),
    path('category-counts/', api_views.category_posts_count, name='category_counts'),
]
