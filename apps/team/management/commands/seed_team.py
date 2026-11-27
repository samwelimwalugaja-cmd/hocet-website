from django.core.management.base import BaseCommand

from apps.team.models import StaffMember

SAMPLE_MEMBERS = [
    {
        "full_name": "Asha Mtumwa",
        "role": "Founder & Director",
        "group": "headquarters",
        "bio": "Mwanzilishi wa HOCET tangu mwaka 2002. Anaongoza dhamira ya kuwapa watoto yatima malezi, elimu na matumaini.",
        "photo": "img/team/sample-1.jpg",
        "phone": "+255 784 396 560",
        "email": "info@hocet.or.tz",
        "facebook": "https://facebook.com/hocet",
        "linkedin": "https://linkedin.com/company/hocet",
        "twitter": "https://twitter.com/hocet",
        "order": 1,
    },
    {
        "full_name": "Hassan Mbilinyi",
        "role": "Accountant",
        "group": "headquarters",
        "bio": "Anasimamia akaunti na ripoti za fedha za HOCET kwa uwazi na uwajibikaji.",
        "photo": "img/team/sample-2.jpg",
        "phone": "+255 712 396 560",
        "email": "finance@hocet.ac.tz",
        "facebook": "",
        "linkedin": "https://linkedin.com/in/hassan-mbilinyi",
        "twitter": "",
        "order": 2,
    },
    {
        "full_name": "Grace Mushi",
        "role": "Social Worker",
        "group": "headquarters",
        "bio": "Anafuatilia ustawi wa watoto na familia zao, hupanga ziara za matibabu na kuhakikisha kila mtoto anapata msaada.",
        "photo": "img/team/sample-5.jpg",
        "phone": "+255 673 292 994",
        "email": "care@hocet.ac.tz",
        "facebook": "https://facebook.com/hocet",
        "linkedin": "",
        "twitter": "https://twitter.com/hocet",
        "order": 3,
    },
    {
        "full_name": "Neema Mwangi",
        "role": "Office Manager",
        "group": "headquarters",
        "bio": "Anaratibu shughuli za ofisi kuu, wageni na mawasiliano ya kila siku ya taasisi.",
        "photo": "img/team/sample-6.jpg",
        "phone": "+255 784 111 222",
        "email": "office@hocet.ac.tz",
        "facebook": "",
        "linkedin": "",
        "twitter": "",
        "order": 4,
    },
    {
        "full_name": "Joseph Kiswaga",
        "role": "Head of School",
        "group": "teacher",
        "bio": "Anasimamia shule ya sekondari ya HOCET, walimu na mtaala wa wanafunzi.",
        "photo": "img/team/sample-2.jpg",
        "phone": "+255 712 222 333",
        "email": "headmaster@hocet.ac.tz",
        "facebook": "",
        "linkedin": "",
        "twitter": "",
        "order": 1,
    },
    {
        "full_name": "Mary Shaban",
        "role": "Senior Teacher",
        "group": "teacher",
        "bio": "Anafundisha sayansi na lugha, na huongoza masomo ya ziada kwa wanafunzi.",
        "photo": "img/team/sample-3.jpg",
        "phone": "+255 673 333 444",
        "email": "teachers@hocet.ac.tz",
        "facebook": "",
        "linkedin": "",
        "twitter": "",
        "order": 2,
    },
    {
        "full_name": "Daniel Mwangi",
        "role": "Agriculture Lead",
        "group": "teacher",
        "bio": "Anaongoza shamba la shule, akifundisha wanafunzi kilimo hai na ujuzi wa kilimo.",
        "photo": "img/team/sample-4.jpg",
        "phone": "+255 784 444 555",
        "email": "farm@hocet.ac.tz",
        "facebook": "",
        "linkedin": "",
        "twitter": "",
        "order": 3,
    },
    {
        "full_name": "Peter Haule",
        "role": "Livestock Officer",
        "group": "teacher",
        "bio": "Anasimamia mradi wa mifugo, akifundisha wanafunzi kutunza wanyama na kusimamia kipato.",
        "photo": "img/team/sample-6.jpg",
        "phone": "+255 712 555 666",
        "email": "livestock@hocet.ac.tz",
        "facebook": "",
        "linkedin": "",
        "twitter": "",
        "order": 4,
    },
]


class Command(BaseCommand):
    help = "Create sample headquarters staff and teachers for the team pages."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete these sample members first so they are recreated from scratch.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            StaffMember.objects.filter(
                full_name__in=[item["full_name"] for item in SAMPLE_MEMBERS]
            ).delete()
            self.stdout.write(self.style.WARNING("Existing sample team members removed."))

        for item in SAMPLE_MEMBERS:
            member, created = StaffMember.objects.update_or_create(
                full_name=item["full_name"],
                defaults=item,
            )
            action = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{action}: {member.full_name}"))

        self.stdout.write(
            self.style.SUCCESS(f"Done. {len(SAMPLE_MEMBERS)} sample people are ready.")
        )
