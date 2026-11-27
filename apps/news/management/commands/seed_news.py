from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.news.models import Post

SAMPLE_POSTS = [
    {
        "title": "Graduation Ceremony 2026: Our Form Four Students Shine",
        "slug": "graduation-ceremony-2026",
        "image": "img/news/sample-graduation.jpg",
        "days_ago": 0,
        "content": (
            "The HOCET community gathered to celebrate our Form Four students as they received their certificates. "
            "Families, teachers and friends filled the hall to witness a moment that many of our children once thought was out of reach.\n\n"
            "This year's ceremony was especially meaningful because every graduate overcame difficult circumstances to reach this milestone. "
            "We are proud of their discipline, courage and love for learning.\n\n"
            "We thank everyone whose support made this day possible. To our graduates: may you carry the HOCET spirit of hope and service wherever you go."
        ),
    },
    {
        "title": "New Classrooms Under Construction Thanks to Donors",
        "slug": "new-classrooms-under-construction",
        "image": "img/news/sample-classrooms.jpg",
        "days_ago": 7,
        "content": (
            "Work has begun on two new classrooms at the HOCET school campus. The project is funded entirely by generous donors who believe that "
            "a safe and comfortable learning space changes everything for a child.\n\n"
            "Once complete, the classrooms will reduce overcrowding and give our teachers the room they need to support every learner individually. "
            "The building plan also includes improved lighting, ventilation and accessible entrances.\n\n"
            "We will share construction updates here as the work progresses. If you would like to support the next phase, please get in touch with our team."
        ),
    },
    {
        "title": "Health Insurance Provided for 50 Vulnerable Children",
        "slug": "health-insurance-for-50-children",
        "image": "img/news/sample-health.jpg",
        "days_ago": 30,
        "content": (
            "Fifty children in our care are now covered by health insurance, giving them reliable access to check-ups, medicine and emergency treatment. "
            "For many families at HOCET, this removes the fear of choosing between school and healthcare.\n\n"
            "The programme was made possible through a partnership with local health providers and the continued support of our donors. "
            "Our social workers will monitor each child's needs and accompany them to appointments.\n\n"
            "Healthy children learn better. This investment in their wellbeing is an investment in their future."
        ),
    },
    {
        "title": "HOCET Celebrates 20+ Years of Giving Hope",
        "slug": "celebrating-20-years-of-hope",
        "image": "img/news/sample-history.jpg",
        "days_ago": 45,
        "content": (
            "More than two decades ago, HOCET opened its doors with a simple promise: every child deserves safety, education and someone who believes in them. "
            "Today, that promise continues to shape everything we do.\n\n"
            "From our first small classroom to a growing school and care programme, we have walked alongside hundreds of children and their families. "
            "Our story is written in the everyday courage of the children who call HOCET home.\n\n"
            "Thank you to the volunteers, teachers, partners and donors who have been part of this journey. Here is to many more years of hope."
        ),
    },
]


class Command(BaseCommand):
    help = "Create sample news posts so the news cards layout can be previewed."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete these sample posts first so they are recreated from scratch.",
        )

    def handle(self, *args, **options):
        slugs = [item["slug"] for item in SAMPLE_POSTS]

        if options["clear"]:
            Post.objects.filter(slug__in=slugs).delete()
            self.stdout.write(self.style.WARNING("Existing sample posts removed."))

        author = get_user_model().objects.filter(is_staff=True).order_by("id").first()
        now = timezone.now()

        for item in SAMPLE_POSTS:
            post, created = Post.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "title": item["title"],
                    "content": item["content"],
                    "image": item["image"],
                    "author": author,
                    "is_published": True,
                },
            )
            published_at = now - timedelta(days=item["days_ago"])
            Post.objects.filter(pk=post.pk).update(created_at=published_at)
            action = "Created" if created else "Updated"
            self.stdout.write(
                self.style.SUCCESS(f"{action}: {post.title} ({published_at:%d %b %Y})")
            )

        self.stdout.write(
            self.style.SUCCESS(f"Done. {len(SAMPLE_POSTS)} sample news posts are ready.")
        )
