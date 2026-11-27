from django.core.management import call_command
from django.test import RequestFactory, TestCase
from django.urls import reverse

from apps.core.context_processors import site_copy
from apps.core.management.commands.seed_demo_data import DEMO_FAQS, DEMO_TEAM
from apps.core.models import FAQ, SiteSettings
from apps.news.models import Post
from apps.projects.models import Project
from apps.shop.models import Product
from apps.team.models import StaffMember


class DemoDataCommandTests(TestCase):
    def _counts(self):
        demo_questions = [value for pair in DEMO_FAQS for value in (pair[0], pair[2])]
        return (
            Project.objects.filter(slug__startswith="demo-").count(),
            Post.objects.filter(slug__startswith="demo-").count(),
            Product.objects.filter(slug__startswith="demo-").count(),
            FAQ.objects.filter(question__in=demo_questions).count(),
            StaffMember.objects.filter(
                full_name__in=[item["full_name"] for item in DEMO_TEAM]
            ).count(),
        )

    def test_seed_creates_demo_rows_and_is_idempotent(self):
        call_command("seed_demo_data", "--clear", verbosity=0)
        counts = self._counts()
        self.assertEqual(counts, (3, 3, 3, 20, 3))

        call_command("seed_demo_data", verbosity=0)
        self.assertEqual(self._counts(), counts)

        site = SiteSettings.load()
        self.assertEqual(site.primary_color, "#0580c7")
        self.assertEqual(site.school_reg_number, "S5068")


class PublicFaqRemovalTests(TestCase):
    def test_public_pages_have_no_faq_sections(self):
        for url in (reverse("core:contact"), reverse("core:sponsor_child")):
            with self.subTest(url=url):
                content = self.client.get(url).content.decode()
                self.assertNotIn("Frequently Asked Questions", content)
                self.assertNotIn("Maswali ya Mara kwa Mara", content)
                self.assertNotIn("faq-item", content)

    def test_site_copy_no_longer_exposes_contact_faq(self):
        context = site_copy(RequestFactory().get("/contact/"))
        self.assertNotIn("contact_faq", context)
