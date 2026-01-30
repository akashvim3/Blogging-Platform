from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from .models import Post, Category, Comment, Newsletter
from .forms import PostForm, CommentForm, NewsletterForm, ContactForm
import json


class HomeView(ListView):
    model = Post
    template_name = 'blog/home.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        queryset = Post.objects.filter(status='published').select_related('author', 'category')
        
        # Filter by category if specified
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by tag if specified
        tag_slug = self.kwargs.get('tag_slug')
        if tag_slug:
            queryset = queryset.filter(tags__slug=tag_slug)
        
        # Search functionality
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(excerpt__icontains=query)
            )
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Add featured posts
        context['featured_posts'] = Post.objects.filter(
            status='published', featured=True
        ).order_by('-created_at')[:3]
        
        # Add popular categories
        context['categories'] = Category.objects.all()[:6]
        
        # Add trending posts
        context['trending_posts'] = Post.objects.filter(
            status='published'
        ).order_by('-views')[:4]
        
        return context

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        return Post.objects.filter(status='published').select_related('author', 'category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Increment view count
        self.object.views += 1
        self.object.save(update_fields=['views'])
        
        # Get related posts
        context['related_posts'] = Post.objects.filter(
            category=self.object.category,
            status='published'
        ).exclude(id=self.object.id)[:3]
        
        # Get comments
        context['comments'] = self.object.comments.filter(
            approved=True, parent=None
        ).prefetch_related('replies')
        
        # Add comment form
        context['comment_form'] = CommentForm()
        
        return context

class CategoryDetailView(DetailView):
    model = Category
    template_name = 'blog/category_detail.html'
    context_object_name = 'category'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get published posts in this category
        posts = self.object.posts.filter(status='published').order_by('-created_at')
        
        # Paginate posts
        paginator = Paginator(posts, 6)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context['posts'] = page_obj
        
        return context

class TagPostsView(ListView):
    model = Post
    template_name = 'blog/tag_posts.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        tag_slug = self.kwargs.get('tag_slug')
        return Post.objects.filter(
            tags__slug=tag_slug,
            status='published'
        ).order_by('-created_at').select_related('author', 'category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag_name'] = self.kwargs.get('tag_slug')
        return context

class SearchView(ListView):
    model = Post
    template_name = 'blog/search_results.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Post.objects.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(excerpt__icontains=query),
                status='published'
            ).distinct().select_related('author', 'category')
        return Post.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_create.html'
    success_url = reverse_lazy('blog:home')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_update.html'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Post updated successfully!')
        return super().form_valid(form)

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'blog/post_delete.html'
    success_url = reverse_lazy('blog:home')
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author or self.request.user.is_staff

class AboutView(DetailView):
    template_name = 'blog/about.html'

    def get_object(self, queryset=None):
        return None

class ContactView(FormView):
    template_name = 'blog/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('blog:contact')

    def form_valid(self, form):
        # Here you would typically send an email
        messages.success(self.request, 'Thank you for your message! We will get back to you soon.')
        return super().form_valid(form)

@login_required
@require_POST
def newsletter_subscribe(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        email = request.POST.get('email')
        if email:
            try:
                newsletter, created = Newsletter.objects.get_or_create(email=email)
                if created:
                    return JsonResponse({'success': True, 'message': 'Subscribed successfully!'})
                else:
                    return JsonResponse({'success': False, 'message': 'Already subscribed!'})
            except Exception as e:
                return JsonResponse({'success': False, 'message': str(e)})
        return JsonResponse({'success': False, 'message': 'Invalid email'})
    return redirect('blog:home')

def ajax_load_more_posts(request):
    offset = int(request.GET.get('offset', 0))
    limit = int(request.GET.get('limit', 6))
    
    posts = Post.objects.filter(status='published').select_related('author', 'category')[offset:offset+limit]
    
    posts_data = []
    for post in posts:
        posts_data.append({
            'id': post.id,
            'title': post.title,
            'slug': post.slug,
            'excerpt': post.excerpt,
            'author': post.author.username,
            'category': post.category.name,
            'created_at': post.created_at.strftime('%B %d, %Y'),
            'featured_image': post.featured_image.url if post.featured_image else None,
            'get_absolute_url': post.get_absolute_url(),
        })
    
    return JsonResponse({
        'posts': posts_data,
        'has_more': Post.objects.filter(status='published').count() > offset + limit
    })
