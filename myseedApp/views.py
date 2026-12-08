from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm, ProfileForm, TagForm
from .models import Post, Profile, Tag


def hello(request):
    return HttpResponse("Hello, World!")


def user_list(request):
    users = User.objects.select_related("profile").order_by("username")
    return render(request, "myseedApp/user_list.html", {"users": users})


# One-to-One: User <-> Profile views


def profile_create(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if hasattr(user, "profile"):
        return redirect("profile_detail", pk=user.profile.pk)

    if request.method == "POST":
        form = ProfileForm(request.POST)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = user
            profile.save()
            return redirect("profile_detail", pk=profile.pk)
    else:
        form = ProfileForm()

    context = {"form": form, "action": "Create", "owner": user}
    return render(request, "myseedApp/profile_form.html", context)


def profile_detail(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    return render(request, "myseedApp/profile_detail.html", {"profile": profile})


def profile_update(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("profile_detail", pk=profile.pk)
    else:
        form = ProfileForm(instance=profile)

    context = {"form": form, "action": "Update", "owner": profile.user}
    return render(request, "myseedApp/profile_form.html", context)


def profile_delete(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    if request.method == "POST":
        profile.delete()
        return redirect("user_list")

    return render(request, "myseedApp/profile_delete.html", {"profile": profile})


# One-to-Many: User -> Posts views


def post_list(request):
    posts = Post.objects.select_related("author")
    return render(request, "myseedApp/post_list.html", {"posts": posts})


def user_posts(request, user_id):
    author = get_object_or_404(User, pk=user_id)
    posts = author.posts.all()
    return render(
        request,
        "myseedApp/user_posts.html",
        {"author": author, "posts": posts},
    )


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "myseedApp/post_detail.html", {"post": post})


def post_create(request, user_id):
    author = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = author
            post.save()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm()

    return render(
        request,
        "myseedApp/post_form.html",
        {"form": form, "action": "Write", "author": author},
    )


def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(
        request,
        "myseedApp/post_form.html",
        {"form": form, "action": "Update", "author": post.author},
    )


def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        author_id = post.author.pk
        post.delete()
        return redirect("user_posts", user_id=author_id)

    return render(request, "myseedApp/post_delete.html", {"post": post})

def tag_list(request):
    tags = Tag.objects.all()
    return render(request, "myseedApp/tag_list.html", {"tags": tags})


def tag_create(request):
    if request.method == "POST":
        form = TagForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("tag_list")
    else:
        form = TagForm()

    return render(request, "myseedApp/tag_form.html", {"form": form})


def tag_detail(request, pk):
    tag = get_object_or_404(Tag, pk=pk)
    posts = tag.posts.select_related("author")
    context = {"tag": tag, "posts": posts}
    return render(request, "myseedApp/tag_detail.html", context)
