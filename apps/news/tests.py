from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Post

User = get_user_model()


class PublicNewsViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.published = Post.objects.create(
            title="Habari ya Jaribio",
            slug="habari-ya-jaribio",
            content="Maudhui ya habari ya jaribio.",
            is_published=True,
        )
        cls.draft = Post.objects.create(
            title="Habari Isiyochapishwa",
            slug="habari-isiyochapishwa",
            content="Maudhui ya rasimu.",
            is_published=False,
        )

    def test_list_shows_only_published_posts(self):
        response = self.client.get(reverse("news:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published.title)
        self.assertNotContains(response, self.draft.title)

    def test_detail_shows_published_post(self):
        response = self.client.get(self.published.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published.title)
        self.assertContains(response, self.published.content)

    def test_detail_hides_draft_post(self):
        response = self.client.get(self.draft.get_absolute_url())
        self.assertEqual(response.status_code, 404)


class StaffNewsManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="stafftest",
            password="TestPass123!",
            is_staff=True,
        )
        cls.post = Post.objects.create(
            title="Habari ya Kuhaririwa",
            slug="habari-ya-kuhaririwa",
            content="Maudhui asili.",
            is_published=True,
        )

    def test_anonymous_user_is_redirected_from_management(self):
        response = self.client.get(reverse("dashboard:news_list"))
        self.assertEqual(response.status_code, 302)

    def test_staff_can_create_post(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:news_create"),
            {
                "title": "Habari Mpya",
                "slug": "habari-mpya",
                "content": "Maudhui mapya.",
                "is_published": "on",
            },
        )
        self.assertRedirects(response, reverse("dashboard:news_list"))
        created = Post.objects.get(slug="habari-mpya")
        self.assertEqual(created.author, self.staff)
        article = self.client.get(created.get_absolute_url())
        self.assertContains(article, "Habari Mpya")
        self.assertContains(article, "Maudhui mapya.")

    def test_staff_can_update_post(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:news_edit", kwargs={"slug": self.post.slug}),
            {
                "title": "Kichwa Kilichosasishwa",
                "slug": self.post.slug,
                "content": "Maudhui yaliyosasishwa.",
                "is_published": "on",
            },
        )
        self.assertRedirects(response, reverse("dashboard:news_list"))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Kichwa Kilichosasishwa")
        article = self.client.get(self.post.get_absolute_url())
        self.assertContains(article, "Kichwa Kilichosasishwa")
        self.assertContains(article, "Maudhui yaliyosasishwa.")
        self.assertNotContains(article, "Maudhui asili.")

    def test_staff_can_delete_post(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:news_delete", kwargs={"slug": self.post.slug})
        )
        self.assertRedirects(response, reverse("dashboard:news_list"))
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())
        self.assertEqual(self.client.get(self.post.get_absolute_url()).status_code, 404)
        self.assertNotContains(
            self.client.get(reverse("news:list")), self.post.title
        )
