from django.db import migrations


PROJECTS = [
    {
        "slug": "ujenzi-wa-madarasa-mipya",
        "title": "Ujenzi wa Madarasa Mipya",
        "title_en": "Building New Classrooms",
        "summary": (
            "Kupanua madarasa ya HOCET ili kila mwanafunzi apate nafasi salama "
            "ya kujifunza na walimu kupata mazingira bora ya kufundishia."
        ),
        "summary_en": (
            "Expanding HOCET classrooms so every student has a safe place to learn "
            "and teachers have a better environment to teach."
        ),
        "description": (
            "HOCET inakua kila mwaka, na madarasa yetu yanahitaji nafasi zaidi. "
            "Mradi huu utajenga madarasa mapya mawili yenye madawati, ubao wa kisasa "
            "na mwanga wa kutosha. Lengo ni kuhakikisha wanafunzi wote wanapata "
            "mazingira bora ya kujifunza bila msongamano.\n\n"
            "Mchango wako unasaidia ujenzi, samani na vifaa vya darasa. Kila mchango, "
            "mkubwa au mdogo, unaleta mwanafunzi mmoja karibu zaidi na elimu bora."
        ),
        "description_en": (
            "HOCET grows every year, and our classrooms need more space. This project "
            "will build two new classrooms with desks, modern blackboards and adequate "
            "lighting. The goal is to ensure every student learns in a comfortable, "
            "uncrowded environment.\n\n"
            "Your gift supports construction, furniture and classroom supplies. Every "
            "donation, big or small, brings one more student closer to a quality education."
        ),
        "status": "active",
        "target_amount": 80000000,
        "raised_amount": 45500000,
        "cover_image": "img/hero/hero-4.jpg",
        "order": 1,
    },
    {
        "slug": "ukarabati-wa-mabweni-ya-watoto",
        "title": "Ukarabati wa Mabweni ya Watoto",
        "title_en": "Renovating the Children's Dormitories",
        "summary": (
            "Kuboresha mabweni ya watoto kwa paa imara, vyoo safi na nafasi ya kutosha "
            "kwa kila mtoto kupumzika na kusoma."
        ),
        "summary_en": (
            "Improving the children's dormitories with sturdy roofs, clean washrooms "
            "and enough space for every child to rest and study."
        ),
        "description": (
            "Nyumba salama ni msingi wa malezi bora. Mradi huu ulikarabati mabweni ya "
            "watoto, kurekebisha paa, kuboresha vyoo na kuongeza nafasi ya kusoma. "
            "Tunashukuru kwa kila mtu aliyeshiriki kufanikisha mradi huu."
        ),
        "description_en": (
            "A safe home is the foundation of good care. This project renovated the "
            "children's dormitories, repaired roofs, improved washrooms and added study "
            "space. We are grateful to everyone who helped make this project a success."
        ),
        "status": "completed",
        "target_amount": 25000000,
        "raised_amount": 25000000,
        "cover_image": "img/hero/hero-3.jpg",
        "order": 2,
    },
    {
        "slug": "bima-za-afya-kwa-watoto-50",
        "title": "Bima za Afya kwa Watoto 50",
        "title_en": "Health Insurance for 50 Children",
        "summary": (
            "Kuwapa watoto 50 wa HOCET bima ya afya ili wapate matibabu ya haraka, "
            "uchunguzi wa mara kwa mara na huduma za dharura bila wasiwasi."
        ),
        "summary_en": (
            "Providing 50 HOCET children with health insurance so they receive prompt "
            "treatment, regular check-ups and emergency care without worry."
        ),
        "description": (
            "Afya ni haki ya kila mtoto. Mradi huu unalenga kuwapatia watoto 50 bima ya "
            "afya inayojumuisha huduma za kliniki, dawa na rufaa hospitalini. "
            "Uchunguzi wa mara kwa mara utasaidia kugundua magonjwa mapema na "
            "kuhakikisha kila mtoto anakua akiwa mzima.\n\n"
            "Mchango wako unagharamia bima ya mwaka kwa mtoto mmoja au zaidi."
        ),
        "description_en": (
            "Health is every child's right. This project aims to provide 50 children with "
            "health insurance covering clinic visits, medicine and hospital referrals. "
            "Regular check-ups will help detect illnesses early and ensure every child "
            "grows up healthy.\n\n"
            "Your gift covers one or more children's annual insurance."
        ),
        "status": "active",
        "target_amount": 15000000,
        "raised_amount": 6250000,
        "cover_image": "img/hero/hero-2.jpg",
        "order": 3,
    },
]


def seed_projects(apps, schema_editor):
    Project = apps.get_model("projects", "Project")

    for data in PROJECTS:
        slug = data["slug"]
        defaults = {key: value for key, value in data.items() if key != "slug"}
        Project.objects.update_or_create(slug=slug, defaults=defaults)


class Migration(migrations.Migration):
    dependencies = [
        ("projects", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_projects, migrations.RunPython.noop),
    ]
