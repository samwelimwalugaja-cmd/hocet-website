from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.core.content import UI
from apps.core.sponsorship import SPONSORSHIP, get_child

from .forms import DonationPledgeForm
from .models import DonationPledge, Project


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
