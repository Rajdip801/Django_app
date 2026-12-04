from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import F, Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Post, Comment


# 1. READ + ADVANCED SEARCH (Q Objects)
class PostListView(ListView):
    model = Post
    template_name = "blog/post_list.html"
    context_object_name = "posts"

    def get_queryset(self):
        queryset = (
            Post.objects.filter(status="published")
            .select_related("author", "category")
            .order_by("-created_at")
        )
        # Safely extract '?q=...' from the URL using .get()
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(content__icontains=query)
                | Q(category__name__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        # Always call super() first so we don't wipe out 'posts'!
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context

# 2. READ SINGLE + ATOMIC VIEW COUNTER (F) + POST COMMENTS
class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_object(self, queryset=None):
        post = super().get_object(queryset)
        # Atomic SQL increment: UPDATE blog_post SET views_count = views_count + 1
        Post.objects.filter(pk=post.pk).update(views_count=F("views_count") + 1)
        post.refresh_from_db()
        return post

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Fetch only top-level comments (parent=None) and prefetch their replies
        context["comments"] = (
            self.object.comments.filter(parent__isnull=True)
            .select_related("author")
            .prefetch_related("replies__author")
        )
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("/admin/login/?next=" + request.path)

        post = self.get_object()
        body = request.POST.get("body", "").strip()
        parent_id = request.POST.get("parent_id")

        if body:
            parent_comment = None
            if parent_id:
                parent_comment = Comment.objects.filter(id=parent_id, post=post).first()
            Comment.objects.create(
                post=post,
                author=request.user,
                parent=parent_comment,
                body=body,
            )
        return redirect("post_detail", slug=post.slug)

# 3. CREATE (New Post)
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    fields = ["title", "category", "content", "status"]
    template_name = "blog/post_form.html"
    success_url = reverse_lazy("post_list")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


# 4. UPDATE (Edit Existing Post)
class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    fields = ["title", "category", "content", "status"]
    template_name = "blog/post_form.html"
    success_url = reverse_lazy("post_list")

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author


# 5. DELETE (Remove Post)
class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = "blog/post_confirm_delete.html"
    success_url = reverse_lazy("post_list")

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author