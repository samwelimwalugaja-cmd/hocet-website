from django.test import TestCase
from django.urls import reverse

from .models import Project


class AllProjectsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.active = Project.objects.create(
            title="Unique Active Water Project",
            slug="unique-active-water-project",
            summary="Clean water for the school.",
            target_amount=1000000,
            status=Project.Status.ACTIVE,
            is_featured=True,
            order=0,
        )
        cls.completed = Project.objects.create(
            title="Unique Completed Library Project",
            slug="unique-completed-library-project",
            summary="A library that was completed.",
            target_amount=800000,
            status=Project.Status.COMPLETED,
            is_featured=True,
            order=1,
        )

    def test_page_lists_active_before_completed(self):
        response = self.client.get(reverse("projects:all_projects"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Our Projects")
        titles = [project.title for project in response.context["projects"]]
        self.assertIn(self.active.title, titles)
        self.assertIn(self.completed.title, titles)
        self.assertLess(titles.index(self.active.title), titles.index(self.completed.title))
        self.assertContains(
            response,
            reverse("projects:donate", kwargs={"slug": self.active.slug}),
        )

    def test_status_filter(self):
        response = self.client.get(
            reverse("projects:all_projects") + "?status=completed"
        )
        self.assertEqual(response.context["active_status"], "completed")
        for project in response.context["projects"]:
            self.assertEqual(project.status, Project.Status.COMPLETED)

    def test_search_by_name(self):
        response = self.client.get(
            reverse("projects:all_projects") + "?q=Unique+Active+Water"
        )
        self.assertEqual(response.context["search_query"], "Unique Active Water")
        titles = [project.title for project in response.context["projects"]]
        self.assertIn(self.active.title, titles)
        self.assertNotIn(self.completed.title, titles)

    def test_pagination_uses_nine_per_page(self):
        for index in range(12):
            Project.objects.create(
                title=f"Paged Project {index}",
                slug=f"paged-project-{index}",
                summary="Summary",
                target_amount=1000,
                status=Project.Status.ACTIVE,
                order=index,
            )
        response = self.client.get(reverse("projects:all_projects"))
        self.assertEqual(len(response.context["projects"]), 9)
        self.assertTrue(response.context["page_obj"].has_next())

    def test_homepage_shows_active_projects_only(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, self.active.title)
        self.assertNotContains(response, self.completed.title)
        self.assertContains(response, reverse("projects:all_projects"))

    def test_navbar_links_to_all_projects(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, reverse("projects:all_projects"))
