from datetime import timedelta

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from apps.core.page_editing import get_page

from .models import Post

PERIOD_DAYS = {"week": 7, "month": 30, "year": 365}


def news_list(request):
    posts = Post.objects.filter(is_published=True).select_related("author")

    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    period = request.GET.get("period", "")

    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(title_en__icontains=query)
            | Q(content__icontains=query)
        )
    if category and category in dict(Post.Category.choices):
        posts = posts.filter(category=category)
    if period in PERIOD_DAYS:
        posts = posts.filter(
            publish_date__gte=timezone.now() - timedelta(days=PERIOD_DAYS[period])
        )

    posts = posts.order_by("-publish_date", "-created_at")
    page_obj = Paginator(posts, 6).get_page(request.GET.get("page"))

    page = dict(get_page("news"))
    page["title"] = "Latest News & Updates"
    page["subtitle"] = (
        "Stay informed about the latest developments, educational updates, "
        "and achievements at HOCET."
    )
    page["eyebrow"] = "News & Events"

    return render(
        request,
        "news/list.html",
        {
            "page": page,
            "posts": page_obj.object_list,
            "page_obj": page_obj,
            "query": query,
            "category": category,
            "period": period,
            "categories": Post.Category.choices,
        },
    )


def news_detail(request, slug):
    post = get_object_or_404(
        Post.objects.select_related("author"),
        slug=slug,
        is_published=True,
    )
    related_posts = (
        Post.objects.filter(is_published=True)
        .exclude(pk=post.pk)
        .select_related("author")[:3]
    )
    return render(
        request,
        "news/detail.html",
        {
            "page": get_page("news"),
            "post": post,
            "related_posts": related_posts,
        },
    )
