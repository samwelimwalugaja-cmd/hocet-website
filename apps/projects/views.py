from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.core.content import UI
from apps.core.sponsorship import SPONSORSHIP, get_child

from .forms import DonationPledgeForm
from .models import DonationPledge, Project


def all_projects(request):
    status = (request.GET.get("status") or "").strip()
    query = (request.GET.get("q") or "").strip()

    projects = Project.objects.all()
    if status in dict(Project.Status.choices):
        projects = projects.filter(status=status)
    if query:
        projects = projects.filter(
            Q(title__icontains=query)
            | Q(title_en__icontains=query)
            | Q(summary__icontains=query)
            | Q(description__icontains=query)
        )

    projects = projects.annotate(
        status_priority=Case(
            When(status=Project.Status.ACTIVE, then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        )
    ).order_by("status_priority", "order", "-created_at")

    page_obj = Paginator(projects, 9).get_page(request.GET.get("page"))
    return render(
        request,
        "pages/all_projects.html",
        {
            "page": {
                "title": "Our Projects",
                "eyebrow": "Projects",
                "subtitle": "Explore the projects that support HOCET children, the school and the community.",
            },
            "projects": page_obj.object_list,
            "page_obj": page_obj,
            "statuses": Project.Status.choices,
            "active_status": status,
            "search_query": query,
            "total_count": Project.objects.count(),
            "filtered_count": page_obj.paginator.count,
        },
    )


def donate(request, slug):
    project = get_object_or_404(Project, slug=slug)

    if request.method == "POST":
        form = DonationPledgeForm(request.POST)
        if form.is_valid():
            pledge = form.save(commit=False)
            pledge.project = project
            child = get_child(request.POST.get("child_slug", ""))
            if child:
                pledge.child_slug = child["slug"]
            pledge.save()
            return redirect("projects:donation_thanks", reference=pledge.reference)
    else:
        try:
            initial_amount = int(request.GET.get("amount", 20000))
        except (TypeError, ValueError):
            initial_amount = 20000
        form = DonationPledgeForm(initial={"amount": max(1000, initial_amount)})

    return render(
        request,
        "pages/project_donate.html",
        {"project": project, "form": form},
    )


def donation_thanks(request, reference):
    pledge = get_object_or_404(DonationPledge, reference=reference)
    return render(
        request,
        "pages/donation_thanks.html",
        {
            "pledge": pledge,
            "child": get_child(pledge.child_slug),
            "story": SPONSORSHIP,
        },
    )


def cancel_subscription(request, reference):
    pledge = get_object_or_404(
        DonationPledge,
        reference=reference,
        is_recurring=True,
    )

    if request.method == "POST":
        if pledge.subscription_status != DonationPledge.SubscriptionStatus.CANCELLED:
            pledge.subscription_status = DonationPledge.SubscriptionStatus.CANCELLED
            pledge.cancelled_at = timezone.now()
            pledge.save(update_fields=["subscription_status", "cancelled_at", "updated_at"])
            messages.success(request, str(UI["subscription_cancelled"]))
        return redirect("projects:cancel_subscription", reference=pledge.reference)

    return render(
        request,
        "pages/cancel_subscription.html",
        {
            "pledge": pledge,
            "child": get_child(pledge.child_slug),
            "story": SPONSORSHIP,
        },
    )
