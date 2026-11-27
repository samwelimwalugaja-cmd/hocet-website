from django.core.paginator import Paginator
from django.shortcuts import render

from apps.core.content import UI
from apps.core.page_editing import get_page

from .models import StaffMember


def _list(request, page_key, group, label):
    members = StaffMember.objects.filter(is_active=True, group=group)
    page_obj = Paginator(members, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "team/list.html",
        {
            "page": get_page(page_key),
            "members": page_obj.object_list,
            "page_obj": page_obj,
            "section_label": label,
        },
    )


def team_list(request):
    return _list(
        request, "our-team", StaffMember.Group.HEADQUARTERS, UI["headquarters"]
    )


def teachers_list(request):
    return _list(
        request, "our-teachers", StaffMember.Group.TEACHER, UI["our_teachers"]
    )
