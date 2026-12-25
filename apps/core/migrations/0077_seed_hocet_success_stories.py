from django.db import migrations


SAMPLE_TITLES = (
    "A Journey Through Education",
    "Leading by Example",
    "Skills for Life",
    "A Community Comes Together",
    "Ana's Journey to Independence",
)

STORIES = [
    {
        "title": "Ev Benjamin Noel Chalk",
        "category": "leadership",
        "story": (
            "Alikataliwa na Baba yake tokea tumboni mwa mama yake, Mama akachukua jukumu "
            "la kumlea. Mnamo mwaka 2009 mama yake alishindwa kumsomesha elimu ya "
            "sekondari, hapo ndipo alipopata nafasi ya kusoma Shule ya Sekondari HOCET. "
            "Alipokuwa HOCET pamoja na masomo ya darasani aliwekeza muda wa kutsha kwenye "
            "kujiifunza bibilia na kuhakikisha ratiba za ibada zinazingatiwa. Wanafunzi "
            "wenzie walimbatiza jina la utani 'Father Church'. Mwaka 2012 alihitimu elimu "
            "ya sekondari na haikuwa bahati kwake kuchaguliwa kujiunga na masomo ya kidato "
            "cha tano. Kutokana na mapenzi yake ya kuhudumia watu kiroho alijiunga na Chuo "
            "cha Biblia (Mwika Bible School) mwaka 2015 na kuhitimu masomo ya Thiolojia "
            "mwaka 2017. Kwa sasa ni Mwinjilisti wa KKKT DMP, ameoa na baraka ya watoto."
        ),
        "achievements": "Amekuwa Mwinjilisti wa KKKT DMP, ameoa na ana baraka ya watoto.",
        "contribution": "Anahudumia jamii kiroho.",
    },
    {
        "title": "Anna Julius",
        "category": "education",
        "story": (
            "Jioni moja ya mwaka 2008 akiwa ni mschana mdogo sana wa miaka 10 tu na "
            "akijutika katika mazingira magumu sana. Alikataliwa na mama yake mzazi na "
            "kuishi na bibi yake. Alijiunga na HOCET mwaka 2008. Baada ya kuhitimu kidato "
            "cha nne, aliendelea na masomo ya uuguzi (Nursing) katika chuo cha Fox Valley "
            "Technical College, Appleton, Wisconsin, Marekani. Kwa sasa ni muuguzi na "
            "anasaidia jamii."
        ),
        "achievements": "Amekuwa muuguzi (Nurse) na anasaidia jamii.",
        "contribution": "Anasaidia jamii kupitia taaluma yake ya uuguzi.",
    },
    {
        "title": "Gustaf Onesmo Guga",
        "category": "skills",
        "story": (
            "Miongoni mwa watoto wa mwanzo kujiunga na HOCET mwaka 2002. Baada ya kujiunga "
            "na HOCET alianza kujifunza ujasiriamali na kushiriki katika miradi mbalimbali. "
            "Baadaye alipata fursa ya kwenda Marekani kusoma na kujifunza biashara. Kwa "
            "sasa ni mfanyabiashara na mwekezaji nchini Marekani. Amekuwa mfano wa "
            "mafanikio kwa vijana wengine."
        ),
        "achievements": "Amekuwa mfanyabiashara na mwekezaji nchini Marekani.",
        "contribution": "Anasaidia HOCET na vijana wengine.",
    },
    {
        "title": "Editha Mwakapimbila",
        "category": "education",
        "story": (
            "Kufika kwangu HOCET ni ushuhuda tosha wa maisha yangu maana bila msaada wa "
            "HOCET nisingeweza kufika hapa nilipo. Nilihitimu kidato cha nne, kisha "
            "nikajiunga na Chuo Kikuu cha Mwenge (Mbeya University of Science and "
            "Technology) kusomea Shahada ya Uhandisi (Civil Engineering). Nimehitimu mwaka "
            "2023. Kwa sasa ninaendelea na masomo ya shahada ya uzamili (Masters) na nina "
            "lengo la kuwa mhandisi mahiri."
        ),
        "achievements": "Amekuwa Mhandisi (Civil Engineer) na anaendelea na masomo ya uzamili.",
        "contribution": "Anasaidia jamii kupitia taaluma yake ya uhandisi.",
    },
    {
        "title": "Hairath",
        "category": "skills",
        "story": (
            "Hairath alijiunga na HOCET akiwa na umri mdogo. Alisoma katika Shule ya "
            "Sekondari HOCET na kuhitimu kidato cha nne mwaka 2022. Baada ya kuhitimu, "
            "alijiunga na mafunzo ya ufundi wa kushona nguo. Kwa sasa ni mshonaji na "
            "anasaidia jamii kwa kutoa huduma za kushona nguo."
        ),
        "achievements": "Amekuwa mshonaji (Tailor) na anasaidia jamii.",
        "contribution": "Anasaidia jamii kupitia taaluma yake ya kushona nguo.",
    },
]


def seed_stories(apps, schema_editor):
    SuccessStory = apps.get_model("core", "SuccessStory")

    for title in SAMPLE_TITLES:
        SuccessStory.objects.filter(
            title=title,
            content__startswith=(
                "Ana was one of the children supported"
                if title == "Ana's Journey to Independence"
                else "Sample story content."
            ),
        ).delete()

    for order, data in enumerate(STORIES, start=1):
        SuccessStory.objects.update_or_create(
            title=data["title"],
            defaults={
                "hero_title": data["title"],
                "hero_description": data["achievements"],
                "category": data["category"],
                "summary": data["achievements"],
                "story": data["story"],
                "achievements": data["achievements"],
                "contribution": data["contribution"],
                "status": "published",
                "order": order,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0076_replace_placeholder_leaders"),
    ]

    operations = [
        migrations.RunPython(seed_stories, migrations.RunPython.noop),
    ]
