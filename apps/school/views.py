from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from apps.core.page_editing import get_page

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
