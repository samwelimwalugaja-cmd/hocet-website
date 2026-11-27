from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.core.models import FAQ, SiteSettings
from apps.news.models import Post
from apps.projects.models import Project
from apps.shop.models import Product
from apps.team.models import StaffMember

DEMO_PROJECTS = [
    {
        "title": "Maktaba ya Shule",
        "title_en": "School Library",
        "slug": "demo-school-library",
        "summary": "Kuongeza vitabu na nafasi ya kusoma kwa wanafunzi wa Form 1 hadi Form 4.",
        "summary_en": "Providing books and a reading space for Form 1 to Form 4 students.",
        "description": "Mradi unalenga kujenga maktaba ndogo yenye vitabu vya kiada na vya ziada kwa wanafunzi wote.",
        "description_en": "The project equips a small library with textbooks and reading materials for all students.",
        "target_amount": 4500000,
        "raised_amount": 1250000,
        "status": Project.Status.ACTIVE,
        "cover_image": "img/hero/hero-2.jpg",
        "order": 1,
    },
    {
        "title": "Mfumo wa Maji Safi",
        "title_en": "Clean Water System",
        "slug": "demo-clean-water",
        "summary": "Kuhakikisha wanafunzi na wafanyakazi wanapata maji safi ya kunywa kila siku.",
        "summary_en": "Ensuring students and staff have clean drinking water every day.",
        "description": "Mradi unajumuisha kisima, matanki na mabomba ya maji ndani ya shule.",
        "description_en": "The project covers a borehole, storage tanks and piping within the school campus.",
        "target_amount": 8200000,
        "raised_amount": 2400000,
        "status": Project.Status.ACTIVE,
        "cover_image": "img/hero/hero-3.jpg",
        "order": 2,
    },
    {
        "title": "Bustani ya Wanafunzi",
        "title_en": "Student Garden",
        "slug": "demo-student-garden",
        "summary": "Kufundisha kilimo cha vitendo kwa kutumia bustani ya mboga shuleni.",
        "summary_en": "Teaching practical horticulture through the school vegetable garden.",
        "description": "Wanafunzi hupanda nyanya, biringanya na mchicha na kusimamia mazao yao.",
        "description_en": "Students plant tomatoes, eggplants and spinach and manage their own produce.",
        "target_amount": 2100000,
        "raised_amount": 2100000,
        "status": Project.Status.COMPLETED,
        "cover_image": "img/hero/hero-4.jpg",
        "order": 3,
    },
]

DEMO_POSTS = [
    {
        "title": "Mavuno Mapya kwenye Bustani ya Shule",
        "title_en": "Fresh Harvest from the School Garden",
        "slug": "demo-garden-harvest",
        "image": "img/news/sample-classrooms.jpg",
        "days_ago": 2,
        "content": (
            "Wanafunzi wa HOCET Secondary School wamevuna nyanya na mchicha kutoka kwenye bustani yao. "
            "Mazao yanatumika jikoni na sehemu huuzwa kwa jamii ili kudumisha shule.\n\n"
            "Mradi huu unawafundisha wanafunzi kilimo cha vitendo na kujitegemea."
        ),
    },
    {
        "title": "Wanafunzi Wapokea Vitabu Vipya",
        "title_en": "Students Receive New Books",
        "slug": "demo-new-books",
        "image": "img/news/sample-history.jpg",
        "days_ago": 9,
        "content": (
            "Wafadhili wametoa vitabu vipya kwa wanafunzi wa Form 1 hadi Form 4. "
            "Vitabu hivi vinasaidia katika masomo yote na vinapatikana bure kwa wanafunzi.\n\n"
            "Tunashukuru wote waliochangia kwa wakati na rasilimali zao."
        ),
    },
    {
        "title": "Mkutano wa Wazazi na Walimu",
        "title_en": "Parents and Teachers Meeting",
        "slug": "demo-parents-meeting",
        "image": "img/news/sample-graduation.jpg",
        "days_ago": 21,
        "content": (
            "Shule ilifanya mkutano na wazazi kujadili maendeleo ya wanafunzi na mipango ya muhula ujao. "
            "Wazazi walipokea taarifa za matokeo na ushauri kutoka kwa walimu.\n\n"
            "Ushirikiano kati ya shule na familia ni msingi wa mafanikio ya kila mtoto."
        ),
    },
]

DEMO_PRODUCTS = [
    {
        "title": "Mayai ya Kuku",
        "title_en": "Farm Eggs",
        "slug": "demo-farm-eggs",
        "category": Product.Category.FARM,
        "summary": "Mayai mapya kutoka kwenye mradi wa kuku wa shule.",
        "summary_en": "Fresh eggs from the school poultry project.",
        "description": "Mayai yanatoka kwa kuku 250 wanaotaga katika mradi wa shule.",
        "description_en": "Eggs come from the 250 egg-laying chickens in the school project.",
        "impact": "Mauzo yanadumisha mradi wa kuku na kugharamia shughuli za wanafunzi.",
        "impact_en": "Sales sustain the poultry project and fund student activities.",
        "image": "img/shop/farm.jpg",
        "unit_prices": {"piece": 700, "tray": 8500},
        "stock": 40,
        "order": 1,
    },
    {
        "title": "Nyanya za Bustani",
        "title_en": "Garden Tomatoes",
        "slug": "demo-garden-tomatoes",
        "category": Product.Category.FARM,
        "summary": "Nyanya safi zilizolimwa na wanafunzi wa shule.",
        "summary_en": "Fresh tomatoes grown by the students.",
        "description": "Nyanya hupandwa na kuvunwa kwenye bustani ya shule.",
        "description_en": "The tomatoes are planted and harvested in the school garden.",
        "impact": "Mauzo yanasaidia kudumisha miradi ya kilimo ya shule.",
        "impact_en": "Sales help sustain the school's farming projects.",
        "image": "img/shop/all.jpg",
        "unit_prices": {"kilo": 1500, "pack": 8000},
        "stock": 60,
        "order": 2,
    },
    {
        "title": "Shati la HSS",
        "title_en": "HSS T-Shirt",
        "slug": "demo-hss-t-shirt",
        "category": Product.Category.MERCHANDISE,
        "summary": "Shati la utambulisho wa HOCET Secondary School.",
        "summary_en": "Branded HOCET Secondary School t-shirt.",
        "description": "Shati la rangi ya HOCET linalopatikana kwa ukubwa tofauti.",
        "description_en": "HOCET-branded shirt available in different sizes.",
        "impact": "Mauzo yanaunga mkono shughuli za wanafunzi na shule.",
        "impact_en": "Sales support student and school activities.",
        "image": "img/shop/merchandise.jpg",
        "unit_prices": {"piece": 12000},
        "stock": 25,
        "order": 3,
    },
]

DEMO_FAQS = [
    (
        "Who founded HOCET in 2002?",
        "HOCET was founded in 2002 by Hezekia Mwalugaja in Hananasif, Dar es Salaam.",
        "HOCET ilianzishwa na nani mwaka 2002?",
        "HOCET ilianzishwa mwaka 2002 na Hezekia Mwalugaja huko Hananasif, Dar es Salaam.",
    ),
    (
        "What does HSS stand for?",
        "HSS stands for HOCET Secondary School, the secondary school of HOCET.",
        "HSS inasimamia nini?",
        "HSS inasimamia HOCET Secondary School, shule ya sekondari ya HOCET.",
    ),
    (
        "Do students at HSS pay school fees?",
        "No. HSS offers free secondary education to orphaned and vulnerable students.",
        "Wanafunzi wa HSS wanalipa ada ya shule?",
        "Hapana. HSS hutoa elimu ya sekondari ya bure kwa wanafunzi yatima na walio katika mazingira hatarishi.",
    ),
    (
        "Do students receive meals at HSS?",
        "Yes. Boarding students receive meals as part of their education at HSS.",
        "Wanafunzi wanapata chakula katika HSS?",
        "Ndiyo. Wanafunzi wa u bweni wanapata chakula kama sehemu ya elimu yao katika HSS.",
    ),
    (
        "What is the school registration number?",
        "HOCET Secondary School registration number is S5068.",
        "Namba ya usajili wa shule ni gani?",
        "Namba ya usajili wa HOCET Secondary School ni S5068.",
    ),
    (
        "What is HOCET's TIN number?",
        "HOCET's TIN number is 104626890.",
        "Namba ya TIN ya HOCET ni gani?",
        "Namba ya TIN ya HOCET ni 104626890.",
    ),
    (
        "Which languages does the HOCET AI assistant understand?",
        "The HOCET AI assistant answers in both Swahili and English.",
        "Msaidizi wa AI wa HOCET anaelewa lugha gani?",
        "Msaidizi wa AI wa HOCET anajibu kwa Kiswahili na Kiingereza.",
    ),
    (
        "How can I chat with the HOCET AI assistant?",
        "Use the chat button at the bottom right of the website to ask the HOCET AI assistant.",
        "Ninawezaje kuongea na msaidizi wa AI wa HOCET?",
        "Tumia kitufe cha gumzo kilicho chini kulia kwenye tovuti ili kuuliza msaidizi wa AI wa HOCET.",
    ),
    (
        "How can I request a donation receipt?",
        "Please email info@hocet.or.tz to request a donation receipt.",
        "Ninawezaje kuomba risiti ya mchango?",
        "Tafadhali tuma barua pepe kwa info@hocet.or.tz ili kuomba risiti ya mchango.",
    ),
    (
        "Can supporters visit HOCET?",
        "Please contact info@hocet.or.tz to arrange a visit to HOCET.",
        "Wafadhili wanaweza kutembelea HOCET?",
        "Tafadhali wasiliana na info@hocet.or.tz ili kupanga ziara katika HOCET.",
    ),
]

DEMO_TEAM = [
    {
        "full_name": "Asha Mwalugaja",
        "role": "Community Coordinator",
        "role_en": "Community Coordinator",
        "group": StaffMember.Group.HEADQUARTERS,
        "bio": "Anaratibu shughuli za jamii na mawasiliano na wazazi wa wanafunzi.",
        "photo": "img/team/sample-1.jpg",
        "email": "info@hocet.or.tz",
        "order": 1,
    },
    {
        "full_name": "Juma Abdallah",
        "role": "Mwalimu wa Kilimo",
        "role_en": "Agriculture Teacher",
        "group": StaffMember.Group.TEACHER,
        "bio": "Anafundisha kilimo cha vitendo na kusimamia miradi ya bustani ya shule.",
        "photo": "img/team/sample-2.jpg",
        "subject": "Agriculture",
        "since_year": 2018,
        "order": 2,
    },
    {
        "full_name": "Neema Hassan",
        "role": "Mwalimu wa Sayansi",
        "role_en": "Science Teacher",
        "group": StaffMember.Group.TEACHER,
        "bio": "Anafundisha sayansi na kusaidia wanafunzi kujiandaa kwa mitihani ya mwisho.",
        "photo": "img/team/sample-3.jpg",
        "subject": "Science",
        "since_year": 2020,
        "order": 3,
    },
]

DEMO_SITE_SETTINGS = {
    "primary_color": "#0580c7",
    "secondary_color": "#046ea9",
    "header_bg_color": "#0580c7",
    "footer_bg_color": "#0580c7",
    "text_color": "#333333",
    "heading_color": "#333333",
    "background_color": "#ffffff",
    "founder_name": "Hezekia Mwalugaja",
    "founder_role": "Founder and Director",
    "institution_name": "Hananasif Orphanage Centre Trust Fund",
    "trusteeship_ref": "3140",
    "tin": "104626890",
    "school_name": "HOCET Secondary School",
    "school_reg_number": "S5068",
    "necta_centre_number": "S5661",
    "phone": "+255 784 396 560",
    "email": "info@hocet.or.tz",
    "contact_email": "info@hocet.or.tz",
    "address": "Hananasif, Kinondoni, Dar es Salaam, Tanzania",
    "facebook_url": "https://facebook.com/hocet",
    "instagram_url": "https://instagram.com/hocet",
    "dashboard_footer_copyright": "© 2026 HOCET. All Rights Reserved.",
    "dashboard_footer_designed_by": "Samweli Mwalugaja",
}


class Command(BaseCommand):
    help = "Seed demo projects, news, shop products, chatbot FAQs, staff and site settings."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Remove demo rows before seeding again.",
        )

    def _clear(self):
        totals = {
            "projects": Project.all_objects.filter(
                slug__in=[item["slug"] for item in DEMO_PROJECTS]
            ).hard_delete()[0],
            "news": Post.all_objects.filter(
                slug__in=[item["slug"] for item in DEMO_POSTS]
            ).hard_delete()[0],
            "products": Product.all_objects.filter(
                slug__in=[item["slug"] for item in DEMO_PRODUCTS]
            ).hard_delete()[0],
            "team": StaffMember.all_objects.filter(
                full_name__in=[item["full_name"] for item in DEMO_TEAM]
            ).hard_delete()[0],
            "chatbot_faqs": FAQ.all_objects.filter(
                question__in=[
                    value
                    for pair in DEMO_FAQS
                    for value in (pair[0], pair[2])
                ]
            ).hard_delete()[0],
        }
        removed = sum(totals.values())
        self.stdout.write(self.style.WARNING(f"Removed {removed} demo rows: {totals}"))

    def _seed_projects(self):
        created = 0
        for item in DEMO_PROJECTS:
            _project, was_created = Project.objects.update_or_create(
                slug=item["slug"], defaults=item
            )
            created += int(was_created)
        return created

    def _seed_news(self):
        author = get_user_model().objects.filter(is_staff=True).order_by("id").first()
        created = 0
        for item in DEMO_POSTS:
            data = {key: value for key, value in item.items() if key != "days_ago"}
            data["author"] = author
            data["is_published"] = True
            post, was_created = Post.objects.update_or_create(
                slug=item["slug"], defaults=data
            )
            publish_date = timezone.now() - timedelta(days=item["days_ago"])
            Post.objects.filter(pk=post.pk).update(
                publish_date=publish_date, created_at=publish_date
            )
            created += int(was_created)
        return created

    def _seed_products(self):
        created = 0
        for item in DEMO_PRODUCTS:
            _product, was_created = Product.objects.update_or_create(
                slug=item["slug"], defaults=item
            )
            created += int(was_created)
        return created

    def _seed_faqs(self):
        created = 0
        for english_question, english_answer, swahili_question, swahili_answer in DEMO_FAQS:
            for question, answer, language in (
                (english_question, english_answer, FAQ.Language.ENGLISH),
                (swahili_question, swahili_answer, FAQ.Language.SWAHILI),
            ):
                _faq, was_created = FAQ.objects.update_or_create(
                    question=question,
                    language=language,
                    defaults={
                        "answer": answer,
                        "source": FAQ.Source.SEED,
                        "is_active": True,
                    },
                )
                created += int(was_created)
        return created

    def _seed_team(self):
        created = 0
        for item in DEMO_TEAM:
            _member, was_created = StaffMember.objects.update_or_create(
                full_name=item["full_name"], defaults=item
            )
            created += int(was_created)
        return created

    def _seed_site_settings(self):
        site = SiteSettings.load()
        for field, value in DEMO_SITE_SETTINGS.items():
            setattr(site, field, value)

        logo = Path(settings.BASE_DIR) / "static" / "images" / "logos" / "hocet_blue_logo.png"
        if logo.exists():
            for field, name in (
                ("logo", "site/hocet_blue_logo.png"),
                ("favicon", "site/hocet_favicon.png"),
            ):
                if getattr(site, field):
                    continue
                if not default_storage.exists(name):
                    with logo.open("rb") as handle:
                        default_storage.save(name, File(handle))
                setattr(site, field, name)

        site.save()
        cache.delete_many(["hocet_homepage_content:texts", "hocet_site_settings"])
        return site

    def handle(self, *args, **options):
        if options["clear"]:
            self._clear()

        created = (
            self._seed_projects()
            + self._seed_news()
            + self._seed_products()
            + self._seed_faqs()
            + self._seed_team()
        )
        site = self._seed_site_settings()

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data ready: {created} new rows across projects, news, shop, "
                f"chatbot FAQs and team."
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Site settings updated for {site.institution_name} "
                f"({site.primary_color})."
            )
        )
