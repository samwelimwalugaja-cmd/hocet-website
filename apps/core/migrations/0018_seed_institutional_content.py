from django.db import migrations


HOME_UPDATES = {
    "hero_heading_top": "Empowering Vulnerable Children Through",
    "hero_heading_highlight": "Education, Care and Opportunity.",
    "hero_heading_bottom": "",
    "hero_intro": (
        "At Hananasif Orphanage Centre Trust Fund (HOCET), we believe every child "
        "deserves an opportunity to learn, grow, and build a brighter future. Through "
        "education, care, and community support, we are committed to helping orphaned "
        "and vulnerable children become confident, responsible, and productive members "
        "of society."
    ),
    "hero_donate_label": "Support Our Work",
    "hero_more_label": "Discover Our Mission",
    "about_eyebrow": "Welcome to HOCET",
    "about_title": "Welcome to Hananasif Orphanage Centre Trust Fund",
    "about_body1": (
        "Welcome to Hananasif Orphanage Centre Trust Fund (HOCET), an institution "
        "established in 2002 with a commitment to improving the lives and future "
        "prospects of orphaned and vulnerable children. We believe that every child "
        "deserves access to education, guidance, care, and opportunities that enable "
        "them to reach their full potential."
    ),
    "about_body2": (
        "Through our commitment to education and child development, HOCET works to "
        "create an environment where children are encouraged to develop academically, "
        "socially, morally, and personally. Our institution continues to focus on "
        "building a supportive foundation that prepares young people to become "
        "responsible citizens and contributors to national development."
    ),
    "about_mission_body": (
        "To support and empower orphaned and vulnerable children through quality "
        "education, responsible care, guidance, and opportunities that promote their "
        "personal development, self-reliance, and meaningful participation in society."
    ),
    "about_vision_body": (
        "A Tanzania where orphaned and vulnerable children are directly connected to "
        "the economy through a healthy, productive, and well-supported community, "
        "equipped to become agents of economic transformation and future national "
        "leaders."
    ),
    "footer_about": (
        "Hananasif Orphanage Centre Trust Fund (HOCET) is an institution established "
        "in 2002 with a commitment to supporting orphaned and vulnerable children "
        "through education, care, and opportunities for personal development. Through "
        "HOCET Secondary School and its institutional mission, HOCET strives to "
        "empower young people to become responsible, productive, and confident members "
        "of society."
    ),
}

NEW_HOME_TEXT = [
    (
        "welcome_title",
        "About",
        "Kichwa: Karibu HOCET",
        "Welcome to HOCET",
        "Welcome to HOCET",
        "short",
    ),
    (
        "welcome_body1",
        "About",
        "Aya ya kwanza: Karibu",
        "HOCET was established in 2002 with a commitment to improving the lives of "
        "orphaned and vulnerable children through education, care and opportunity.",
        "HOCET was established in 2002 with a commitment to improving the lives of "
        "orphaned and vulnerable children through education, care and opportunity.",
        "long",
    ),
    (
        "welcome_body2",
        "About",
        "Aya ya pili: Karibu",
        "Every child deserves access to education, guidance, care, and opportunities "
        "that enable them to reach their full potential.",
        "Every child deserves access to education, guidance, care, and opportunities "
        "that enable them to reach their full potential.",
        "long",
    ),
    (
        "commitment_title",
        "About",
        "Kichwa: Kujitolea kwetu",
        "Our Commitment",
        "Our Commitment",
        "short",
    ),
    (
        "commitment_body",
        "About",
        "Maandishi: Kujitolea kwetu",
        "At HOCET, our commitment goes beyond providing access to education. We "
        "believe in helping children discover their abilities, develop positive "
        "values, and gain the confidence to pursue meaningful opportunities. By "
        "investing in children today, we contribute to a stronger and more "
        "responsible generation for tomorrow.",
        "At HOCET, our commitment goes beyond providing access to education. We "
        "believe in helping children discover their abilities, develop positive "
        "values, and gain the confidence to pursue meaningful opportunities. By "
        "investing in children today, we contribute to a stronger and more "
        "responsible generation for tomorrow.",
        "long",
    ),
    (
        "school_section_title",
        "About",
        "Kichwa: Shule yetu",
        "Our School",
        "Our School",
        "short",
    ),
    (
        "school_section_body",
        "About",
        "Maandishi: Shule yetu",
        "HOCET Secondary School is an important part of our institutional commitment "
        "to education. The school provides Ordinary Level Secondary Education from "
        "Form One to Form Four, supporting learners in their academic development and "
        "preparation for future opportunities.",
        "HOCET Secondary School is an important part of our institutional commitment "
        "to education. The school provides Ordinary Level Secondary Education from "
        "Form One to Form Four, supporting learners in their academic development and "
        "preparation for future opportunities.",
        "long",
    ),
    (
        "cta_title",
        "Website",
        "Kichwa: Wito wa kushiriki",
        "Be Part of a Child's Brighter Future.",
        "Be Part of a Child's Brighter Future.",
        "short",
    ),
    (
        "cta_body",
        "Website",
        "Maandishi: Wito wa kushiriki",
        "Your support, partnership, and commitment can help create opportunities for "
        "children who need them most. Join HOCET in making education and a better "
        "future more accessible to orphaned and vulnerable children.",
        "Your support, partnership, and commitment can help create opportunities for "
        "children who need them most. Join HOCET in making education and a better "
        "future more accessible to orphaned and vulnerable children.",
        "long",
    ),
]

IMPACT_STATS = [
    ("Watoto Waliosaidiwa", "Children Supported", "500+", "users", 1),
    ("Wanafunzi Walioelimishwa", "Students Educated", "4", "graduation", 2),
    ("Miradi Imekamilika", "Projects Completed", "20+", "target", 3),
]

PROGRAMS = [
    {
        "slug": "child-welfare",
        "title": "Malezi na Ustawi wa Mtoto",
        "title_en": "Child Welfare and Care",
        "subtitle": "The well-being, dignity, and development of children are central to the purpose of HOCET.",
        "objectives": "To protect children's dignity and create a supportive environment where orphaned and vulnerable children can learn and grow.",
        "beneficiaries": "Orphaned and vulnerable children in the Hananasif community and beyond.",
        "activities": "Responsible care, protection, guidance, counselling and access to learning opportunities.",
        "achievements": "A safe environment where children are respected, encouraged to learn and given opportunities to develop their abilities.",
    },
    {
        "slug": "education-support",
        "title": "Msaada wa Elimu",
        "title_en": "Education Support",
        "subtitle": "Education is a powerful tool for reducing inequality and creating opportunities for social and economic development.",
        "objectives": "To provide quality Ordinary Level secondary education and help students acquire the knowledge and confidence needed for further education.",
        "beneficiaries": "Orphaned and vulnerable students enrolled at HOCET Secondary School (Form 1 - 4).",
        "activities": "Classroom learning, academic support, books, uniforms, mentoring and personal development.",
        "achievements": "Students are developing academic abilities and preparing for future opportunities through HOCET Secondary School.",
    },
    {
        "slug": "health-nutrition",
        "title": "Afya na Lishe",
        "title_en": "Health and Nutrition",
        "subtitle": "The physical well-being of children is an important part of their overall development.",
        "objectives": "To promote children's health, hygiene and proper nutrition as part of a supportive learning environment.",
        "beneficiaries": "Children and students supported by HOCET.",
        "activities": "Health awareness, hygiene practices, nutritious meals and responsible care.",
        "achievements": "A healthier environment that supports learning, concentration, growth and personal well-being.",
    },
    {
        "slug": "community-outreach",
        "title": "Ushirikiano na Jamii",
        "title_en": "Community Outreach",
        "subtitle": "Building a supportive community requires cooperation, compassion, and shared responsibility.",
        "objectives": "To encourage solidarity, social responsibility and collaboration among individuals and organisations.",
        "beneficiaries": "Children, families, schools, community groups and development partners.",
        "activities": "Community engagement, outreach initiatives, volunteering and institutional partnerships.",
        "achievements": "Stronger cooperation between HOCET and the community in creating opportunities for vulnerable children.",
    },
    {
        "slug": "development-projects",
        "title": "Miradi ya Maendeleo",
        "title_en": "Development Projects",
        "subtitle": "Sustainable development requires planning, cooperation, responsible resource management, and long-term commitment.",
        "objectives": "To strengthen institutional capacity in support of education and vulnerable children.",
        "beneficiaries": "The school, students, families and the wider HOCET community.",
        "activities": "Approved development initiatives, agricultural school projects, resource mobilisation and monitoring.",
        "achievements": "Improved institutional capacity and practical learning projects that help sustain the school.",
    },
]


def forwards(apps, schema_editor):
    HomeText = apps.get_model("core", "HomeText")
    for key, value in HOME_UPDATES.items():
        HomeText.objects.filter(key=key).update(value=value, value_en=value)
    for key, section, label, sw, en, _kind in NEW_HOME_TEXT:
        HomeText.objects.update_or_create(
            key=key,
            defaults={
                "section": section,
                "label": label,
                "value": sw,
                "value_en": en,
            },
        )

    ImpactStat = apps.get_model("core", "ImpactStat")
    for label, label_en, value, icon, order in IMPACT_STATS:
        ImpactStat.objects.get_or_create(
            label=label_en,
            defaults={
                "label": label,
                "label_en": label_en,
                "value": value,
                "icon": icon,
                "order": order,
            },
        )

    Program = apps.get_model("core", "Program")
    for order, data in enumerate(PROGRAMS, start=1):
        Program.objects.update_or_create(
            slug=data["slug"],
            defaults={
                "title": data["title"],
                "title_en": data["title_en"],
                "subtitle": data["subtitle"],
                "subtitle_en": data["subtitle"],
                "objectives": data["objectives"],
                "objectives_en": data["objectives"],
                "beneficiaries": data["beneficiaries"],
                "beneficiaries_en": data["beneficiaries"],
                "activities": data["activities"],
                "activities_en": data["activities"],
                "achievements": data["achievements"],
                "achievements_en": data["achievements"],
                "order": order,
            },
        )


def backwards(apps, schema_editor):
    HomeText = apps.get_model("core", "HomeText")
    HomeText.objects.filter(key__in=[item[0] for item in NEW_HOME_TEXT]).delete()
    ImpactStat = apps.get_model("core", "ImpactStat")
    ImpactStat.objects.filter(label_en__in=[item[1] for item in IMPACT_STATS]).delete()
    Program = apps.get_model("core", "Program")
    Program.objects.filter(slug__in=[item["slug"] for item in PROGRAMS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0017_institutional_content"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]
