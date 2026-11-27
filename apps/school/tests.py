from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.shop.models import Product

from .models import SchoolProject


class SchoolProjectsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.get(slug="nyanya")
        cls.active = SchoolProject.objects.create(
            name="Kilimo cha Nyanya",
            description="Mradi wa kilimo cha nyanya.",
            image="img/shop/farm.jpg",
            product=cls.product,
            is_active=True,
        )
        cls.suspended = SchoolProject.objects.create(
            name="Mradi Uliositishwa",
            description="Mradi ambao umesitishwa.",
            is_active=False,
            order=2,
        )
        cls.staff = get_user_model().objects.create_user(
            username="school.staff", password="StrongPass123!", is_staff=True
        )

    def test_public_projects_page_shows_cards_and_status(self):
        response = self.client.get(reverse("school:projects"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.active.name)
        self.assertContains(response, self.suspended.name)
        self.assertContains(response, "Active")
        self.assertContains(response, "Suspended")
        self.assertContains(response, reverse("shop:product_detail", kwargs={"pk": self.product.pk}))

    def test_get_involved_navbar_has_school_links(self):
        response = self.client.get("/")
        self.assertContains(response, "HOCET SECONDARY")
        self.assertContains(response, reverse("school:projects"))
        self.assertContains(response, reverse("core:school_academics"))

    def test_staff_can_manage_school_projects(self):
        self.client.force_login(self.staff)
        list_url = reverse("dashboard:school_project_list")
        self.assertContains(self.client.get(list_url), "Kilimo cha Nyanya")

        response = self.client.post(
            reverse("dashboard:school_project_create"),
            {
                "name": "Kuku wa Mayai (Test)",
                "name_en": "Egg Project (Test)",
                "description": "Mradi wa kuku.",
                "description_en": "Chicken project.",
                "is_active": "on",
                "assigned_forms": SchoolProject.Form.ALL,
                "product": Product.objects.get(slug="mayai").pk,
                "order": 3,
            },
        )
        self.assertEqual(response.status_code, 302)
        project = SchoolProject.objects.get(name="Kuku wa Mayai (Test)")
        self.assertEqual(project.product.slug, "mayai")
        public_url = reverse("school:projects")
        self.assertContains(self.client.get(public_url), "Kuku wa Mayai (Test)")

        response = self.client.post(
            reverse("dashboard:school_project_toggle", kwargs={"pk": project.pk})
        )
        self.assertEqual(response.status_code, 302)
        project.refresh_from_db()
        self.assertFalse(project.is_active)

        response = self.client.get(
            reverse("dashboard:school_project_edit", kwargs={"pk": project.pk})
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            reverse("dashboard:school_project_delete", kwargs={"pk": project.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.client.post(
            reverse("dashboard:school_project_delete", kwargs={"pk": project.pk})
        )
        self.assertFalse(SchoolProject.objects.filter(pk=project.pk).exists())
        self.assertTrue(
            SchoolProject.all_objects.filter(pk=project.pk, is_deleted=True).exists()
        )
        self.assertNotContains(self.client.get(public_url), "Kuku wa Mayai (Test)")

        response = self.client.post(
            reverse("dashboard:restore", kwargs={"model_key": "school_project", "pk": project.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(public_url), "Kuku wa Mayai (Test)")
