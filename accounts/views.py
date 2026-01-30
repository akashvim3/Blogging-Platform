from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count
from django.views.generic import DetailView
from blog.models import Post
from .forms import (
    CustomUserCreationForm, UserUpdateForm,
    ProfileUpdateForm, CustomPasswordChangeForm
)


def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('accounts:login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile_view(request):
    user_posts = Post.objects.filter(author=request.user).order_by('-created_at')
    paginator = Paginator(user_posts, 6)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    context = {
        'posts': posts,
        'total_posts': user_posts.count(),
        'published_posts': user_posts.filter(status='published').count(),
        'draft_posts': user_posts.filter(status='draft').count(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'accounts/profile_edit.html', context)


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, 'Your password has been changed successfully!')
            return redirect('accounts:profile')
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'accounts/change_password.html', {'form': form})


class AuthorDetailView(DetailView):
    model = User
    template_name = 'accounts/author_detail.html'
    context_object_name = 'author'
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        author = self.get_object()

        posts_list = Post.objects.filter(
            author=author,
            status='published'
        ).order_by('-created_at')

        paginator = Paginator(posts_list, 6)
        page_number = self.request.GET.get('page')
        posts = paginator.get_page(page_number)

        context.update({
            'posts': posts,
            'total_posts': posts_list.count(),
            'categories': author.posts.filter(status='published').values('category__name', 'category__slug').annotate(
                count=Count('category')),
        })
        return context


@login_required
def dashboard_view(request):
    user_posts = Post.objects.filter(author=request.user)
    recent_posts = user_posts.order_by('-created_at')[:5]

    stats = {
        'total_posts': user_posts.count(),
        'published_posts': user_posts.filter(status='published').count(),
        'draft_posts': user_posts.filter(status='draft').count(),
        'total_views': sum(post.views for post in user_posts),
        'total_comments': sum(post.comments.count() for post in user_posts),
    }

    context = {
        'stats': stats,
        'recent_posts': recent_posts,
    }
    return render(request, 'accounts/dashboard.html', context)
