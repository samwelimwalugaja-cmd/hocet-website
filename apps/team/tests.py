from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import StaffMember

User = get_user_model()


class PublicTeamPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.active = StaffMember.objects.create(
            full_name="Asha Mtumwa",
            role="Founder",
            bio="Mwanzilishi wa HOCET.",
            is_active=True,
        )
        cls.inactive = StaffMember.objects.create(
            full_name="Former Member",
            role="Teacher",
            bio="Hafanyi kazi tena.",
            is_active=False,
        )

    def test_page_loads_and_shows_only_active_members(self):
        response = self.client.get(reverse("team:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.active.full_name)
        self.assertNotContains(response, self.inactive.full_name)

    def test_navbar_follows_new_information_architecture(self):
        response = self.client.get("/")
        self.assertContains(response, reverse("core:about_leadership"))
        self.assertNotContains(response, reverse("team:list"))


class StaffTeamManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="teamstaff",
            password="TestPass123!",
            is_staff=True,
        )
        cls.member = StaffMember.objects.create(
            full_name="Mary Shaban",
            role="Teacher",
            bio="Mwalimu.",
        )

    def test_anonymous_user_is_redirected(self):
        response = self.client.get(reverse("dashboard:team_list"))
        self.assertEqual(response.status_code, 302)

    def test_staff_can_create_member(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:team_create"),
            {
                "group": "headquarters",
                "full_name": "New Member",
                "role": "Social Worker",
                "bio": "Maelezo.",
                "is_active": "on",
                "order": 7,
            },
        )
        self.assertRedirects(
            response, reverse("dashboard:team_list") + "?group=headquarters"
        )
        self.assertTrue(StaffMember.objects.filter(full_name="New Member").exists())
        self.assertContains(self.client.get(reverse("team:list")), "New Member")

    def test_staff_can_update_member(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:team_edit", kwargs={"pk": self.member.pk}),
            {
                "group": "headquarters",
                "full_name": "Mary Shaban Updated",
                "role": "Senior Teacher",
                "bio": "Maelezo mapya.",
                "is_active": "on",
                "order": 1,
            },
        )
        self.assertRedirects(
            response, reverse("dashboard:team_list") + "?group=headquarters"
        )
        self.member.refresh_from_db()
        self.assertEqual(self.member.role, "Senior Teacher")
        team_page = self.client.get(reverse("team:list"))
        self.assertContains(team_page, "Mary Shaban Updated")
        self.assertContains(team_page, "Senior Teacher")

    def test_staff_can_delete_member(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:team_delete", kwargs={"pk": self.member.pk})
        )
        self.assertRedirects(
            response, reverse("dashboard:team_list") + "?group=headquarters"
        )
        self.assertFalse(StaffMember.objects.filter(pk=self.member.pk).exists())
        self.assertNotContains(self.client.get(reverse("team:list")), "Mary Shaban")
