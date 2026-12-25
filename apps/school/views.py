from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from apps.core.page_editing import get_page
from apps.team.models import StaffMember

from .models import SchoolProject


def school_projects(request):
    page = get_page("get-involved/our-school/projects")
    projects = SchoolProject.objects.select_related("product")
    page_obj = Paginator(projects, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "school/projects.html",
        {"page": page, "projects": page_obj.object_list, "page_obj": page_obj},
    )


def school_staff(request):
    page = dict(get_page("get-involved/our-school/staff") or {})
    page.setdefault("title", "School Staffs")
    page.setdefault("eyebrow", "HOCET Secondary School")
    page.setdefault("subtitle", "Meet the leadership, teachers and support team who care for and educate our students every day.")
    page.setdefault("image", "img/news/sample-classrooms.jpg")
    page.setdefault("image_alt", "HOCET Secondary School staff")
    page.setdefault("parent", "Our School")
    page.setdefault("parent_url", "core:our_school")
    labels = page.get("labels") or {}
    staff = StaffMember.objects.filter(is_active=True)
    groups = [
        {"key": "leadership", "label": labels.get("leadership", "School Leadership"), "members": staff.filter(group=StaffMember.Group.SCHOOL_LEADERSHIP)},
        {"key": "teachers", "label": labels.get("teachers", "Teachers"), "members": staff.filter(group=StaffMember.Group.TEACHER)},
        {"key": "support", "label": labels.get("support", "Administration & Support"), "members": staff.filter(group=StaffMember.Group.HEADQUARTERS)},
    ]
    return render(
        request,
        "school/staff.html",
        {"page": page, "groups": groups, "total_staff": staff.count()},
    )


def project_detail(request, pk):
    project = get_object_or_404(
        SchoolProject.objects.select_related("product"), pk=pk
    )
    base_page = get_page("get-involved/our-school/projects")
    page = {
        "title": project.display_name,
        "eyebrow": "School Projects",
        "subtitle": project.display_description,
        "image": project.image_url,
        "image_alt": project.display_name,
        "parent": "School Projects",
        "parent_url": "school:projects",
        "base": base_page,
    }
    return render(
        request,
        "school/project_detail.html",
        {
            "page": page,
            "project": project,
            "related_projects": SchoolProject.objects.exclude(pk=project.pk)[:3],
        },
    )
