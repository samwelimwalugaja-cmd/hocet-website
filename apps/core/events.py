"""Gallery event catalogue for HOCET (2010 to present)."""

from django.http import Http404
from django.templatetags.static import static
from django.urls import reverse

from .content import t

START_YEAR = 2010
CURRENT_YEAR = 2026

EVENT_TYPES = [
    {
        "slug": "graduation",
        "name": t("Mahafali", "Graduation"),
        "description": t(
            "Sherehe za kuhitimu kwa wanafunzi wa Form 4, zikiwa na wazazi, walezi na wageni.",
            "Form 4 graduation ceremonies with parents, caregivers and invited guests.",
        ),
        "icon": "graduation",
        "cover_image": "img/hero/hero-1.jpg",
        "years": list(range(CURRENT_YEAR, START_YEAR - 1, -1)),
        "photos": [
            {
                "image": "img/hero/hero-1.jpg",
                "title": t("Wahitimu", "Graduates"),
                "caption": t(
                    "Wahitimu wa HOCET wakiwa na furaha siku ya mahafali.",
                    "HOCET graduates sharing the joy of graduation day.",
                ),
            },
            {
                "image": "img/hero/hero-2.jpg",
                "title": t("Familia na Wageni", "Family and Guests"),
                "caption": t(
                    "Wazazi, walezi na wageni wakishiriki sherehe ya mahafali.",
                    "Parents, caregivers and guests joining the graduation celebration.",
                ),
            },
            {
                "image": "img/hero/hero-3.jpg",
                "title": t("Sherehe", "Celebration"),
                "caption": t(
                    "Muziki, ngoma na tabasamu wakati wa mahafali.",
                    "Music, dance and smiles during the graduation ceremony.",
                ),
            },
            {
                "image": "img/hero/hero-4.jpg",
                "title": t("Wanafunzi", "Students"),
                "caption": t(
                    "Wanafunzi wa HOCET wakiwa tayari kuanza sura mpya ya maisha.",
                    "HOCET students ready to begin a new chapter of their lives.",
                ),
            },
        ],
    },
    {
        "slug": "sports",
        "name": t("Michezo na Riadha", "Sports and Athletics"),
        "description": t(
            "Michezo ya riadha, mpira na michezo ya kitamaduni inayounganisha wanafunzi na walimu.",
            "Athletics, football and traditional games that bring students and teachers together.",
        ),
        "icon": "trophy",
        "cover_image": "img/hero/hero-4.jpg",
        "years": [
            2026,
            2025,
            2024,
            2023,
            2022,
            2021,
            2019,
            2018,
            2016,
            2015,
            2013,
            2012,
            2010,
        ],
        "photos": [
            {
                "image": "img/hero/hero-4.jpg",
                "title": t("Mbio za Wanafunzi", "Student Races"),
                "caption": t(
                    "Wanafunzi wakishiriki mbio za riadha kwenye uwanja wa shule.",
                    "Students taking part in athletics on the school field.",
                ),
            },
            {
                "image": "img/hero/hero-3.jpg",
                "title": t("Michezo ya Mpira", "Football Matches"),
                "caption": t(
                    "Timu za HOCET zikicheza mpira kwa ushirikiano na furaha.",
                    "HOCET teams playing football with teamwork and joy.",
                ),
            },
            {
                "image": "img/hero/hero-1.jpg",
                "title": t("Tuzo za Michezo", "Sports Awards"),
                "caption": t(
                    "Washindi wakipokea tuzo na pongezi kutoka kwa walimu.",
                    "Winners receiving trophies and praise from their teachers.",
                ),
            },
            {
                "image": "img/hero/hero-2.jpg",
                "title": t("Wazazi na Wageni", "Parents and Guests"),
                "caption": t(
                    "Wazazi na wageni wakishangilia wakati wa mashindano.",
                    "Parents and guests cheering during the competitions.",
                ),
            },
        ],
    },
    {
        "slug": "culture",
        "name": t("Siku ya Utamaduni", "Culture Day"),
        "description": t(
            "Ngoma, lugha, sanaa na urithi wa jamii vinavyoonyeshwa na wanafunzi wa HOCET.",
            "Dance, language, art and community heritage showcased by HOCET students.",
        ),
        "icon": "users",
        "cover_image": "img/hero/hero-3.jpg",
        "years": [
            2026,
            2025,
            2023,
            2022,
            2020,
            2019,
            2017,
            2016,
            2014,
            2013,
            2011,
        ],
        "photos": [
            {
                "image": "img/hero/hero-3.jpg",
                "title": t("Ngoma na Muziki", "Dance and Music"),
                "caption": t(
                    "Wanafunzi wakionyesha ngoma na muziki wa kitamaduni.",
                    "Students performing traditional dance and music.",
                ),
            },
            {
                "image": "img/hero/hero-1.jpg",
                "title": t("Mavazi ya Kitamaduni", "Traditional Attire"),
                "caption": t(
                    "Rangi na mavazi yanayoonyesha utajiri wa tamaduni zetu.",
                    "Colours and attire celebrating the richness of our cultures.",
                ),
            },
            {
                "image": "img/hero/hero-2.jpg",
                "title": t("Wageni wa Utamaduni", "Culture Day Guests"),
                "caption": t(
                    "Wageni wakifurahia maonyesho ya wanafunzi.",
                    "Guests enjoying performances by the students.",
                ),
            },
            {
                "image": "img/hero/hero-4.jpg",
                "title": t("Wanafunzi", "Students"),
                "caption": t(
                    "Wanafunzi wakiwa tayari kwa maonyesho ya siku ya utamaduni.",
                    "Students preparing for their Culture Day performances.",
                ),
            },
        ],
    },
    {
        "slug": "visits",
        "name": t("Ziara za Wadau", "Partner Visits"),
        "description": t(
            "Ziara za wadau, wafadhili na marafiki wanaokutana na watoto na kuona miradi ya HOCET.",
            "Visits by partners, donors and friends who meet our children and see HOCET projects.",
        ),
        "icon": "hands",
        "cover_image": "img/hero/hero-2.jpg",
        "years": [2026, 2024, 2022, 2020, 2018, 2017, 2015, 2013, 2011, 2010],
        "photos": [
            {
                "image": "img/hero/hero-2.jpg",
                "title": t("Ziara ya Wadau", "Partner Visit"),
                "caption": t(
                    "Wadau wa HOCET wakikutana na wanafunzi na walimu.",
                    "HOCET partners meeting students and teachers.",
                ),
            },
            {
                "image": "img/hero/hero-4.jpg",
                "title": t("Wanafunzi na Wageni", "Students and Guests"),
                "caption": t(
                    "Wanafunzi wakishiriki mazungumzo na wageni wao.",
                    "Students sharing conversations with their guests.",
                ),
            },
            {
                "image": "img/hero/hero-1.jpg",
                "title": t("Mazungumzo", "Conversations"),
                "caption": t(
                    "Mazungumzo kuhusu maendeleo na fursa kwa watoto.",
                    "Conversations about progress and opportunities for children.",
                ),
            },
            {
                "image": "img/hero/hero-3.jpg",
                "title": t("Shukrani", "Gratitude"),
                "caption": t(
                    "Jamii ya HOCET ikiwashukuru wadau kwa ziara na msaada wao.",
                    "The HOCET community thanking partners for their visit and support.",
                ),
            },
        ],
    },
    {
        "slug": "health",
        "name": t("Siku ya Afya", "Health Day"),
        "description": t(
            "Siku za afya, chanjo, usafi na elimu ya lishe kwa watoto na walezi.",
            "Health days, vaccinations, hygiene and nutrition education for children and caregivers.",
        ),
        "icon": "health",
        "cover_image": "img/hero/hero-4.jpg",
        "years": [2026, 2025, 2024, 2022, 2020, 2018, 2016, 2014, 2012, 2010],
        "photos": [
            {
                "image": "img/hero/hero-4.jpg",
                "title": t("Ufuatiliaji wa Afya", "Health Check-ups"),
                "caption": t(
                    "Wanafunzi wakipata ufuatiliaji wa afya kutoka kwa wataalamu.",
                    "Students receiving health checks from medical professionals.",
                ),
            },
            {
                "image": "img/hero/hero-2.jpg",
                "title": t("Elimu ya Lishe", "Nutrition Education"),
                "caption": t(
                    "Wazazi na walezi wakijifunza kuhusu milo yenye lishe.",
                    "Parents and caregivers learning about nutritious meals.",
                ),
            },
            {
                "image": "img/hero/hero-1.jpg",
                "title": t("Chanjo na Usafi", "Vaccination and Hygiene"),
                "caption": t(
                    "Huduma za chanjo na elimu ya usafi kwa afya bora.",
                    "Vaccination services and hygiene education for better health.",
                ),
            },
            {
                "image": "img/hero/hero-3.jpg",
                "title": t("Milo yenye Lishe", "Nutritious Meals"),
                "caption": t(
                    "Milo yenye lishe ikiandaliwa kwa ajili ya watoto wa HOCET.",
                    "Nutritious meals prepared for HOCET children.",
                ),
            },
        ],
    },
    {
        "slug": "arts",
        "name": t("Sanaa na Vipaji", "Arts and Talent"),
        "description": t(
            "Maonyesho ya muziki, uchoraji, uimbaji na vipaji vingine vya wanafunzi.",
            "Music, painting, singing and other student talents on display.",
        ),
        "icon": "palette",
        "cover_image": "img/hero/hero-3.jpg",
        "years": [
            2026,
            2025,
            2024,
            2023,
            2021,
            2020,
            2018,
            2017,
            2015,
            2014,
            2012,
            2011,
        ],
        "photos": [
            {
                "image": "img/hero/hero-3.jpg",
                "title": t("Maonyesho ya Sanaa", "Art Exhibition"),
                "caption": t(
                    "Wanafunzi wakionyesha kazi zao za sanaa kwa jamii.",
                    "Students displaying their artwork to the community.",
                ),
            },
            {
                "image": "img/hero/hero-1.jpg",
                "title": t("Muziki na Ngoma", "Music and Dance"),
                "caption": t(
                    "Muziki na ngoma vikiongeza furaha kwenye maonyesho.",
                    "Music and dance bringing joy to the showcase.",
                ),
            },
            {
                "image": "img/hero/hero-4.jpg",
                "title": t("Vipaji vya Wanafunzi", "Student Talent"),
                "caption": t(
                    "Wanafunzi wakionyesha vipaji vyao kwa kujiamini.",
                    "Students presenting their talents with confidence.",
                ),
            },
            {
                "image": "img/hero/hero-2.jpg",
                "title": t("Wageni na Wazazi", "Guests and Parents"),
                "caption": t(
                    "Wazazi na wageni wakifurahia maonyesho ya vipaji.",
                    "Parents and guests enjoying the talent showcase.",
                ),
            },
        ],
    },
]


def _find_event_type(kind_slug):
    for event_type in EVENT_TYPES:
        if event_type["slug"] == kind_slug:
            return event_type
    raise Http404("Event type not found")


def _event_type_summary(event_type):
    years = event_type["years"]
    return {
        "slug": event_type["slug"],
        "name": event_type["name"],
        "description": event_type["description"],
        "icon": event_type["icon"],
        "cover_image": event_type["cover_image"],
        "years": years,
        "preview_years": years[:4],
        "year_count": len(years),
        "album_count": len(years),
        "photo_count": len(years) * len(event_type["photos"]),
        "latest_year": years[0],
        "earliest_year": years[-1],
    }


def _build_event(event_type, year):
    photo_count = len(event_type["photos"])
    photos = []

    for index in range(photo_count):
        photo = event_type["photos"][(year + index) % photo_count]
        photos.append(
            {
                "image": photo["image"],
                "title": photo["title"],
                "caption": photo["caption"],
                "allow_download": True,
                "download_name": f"hocet-{event_type['slug']}-{year}-{index + 1}.jpg",
            }
        )

    return {
        "slug": event_type["slug"],
        "kind_slug": event_type["slug"],
        "kind": event_type["name"],
        "year": year,
        "title": t(
            f"{event_type['name'].sw} {year}",
            f"{event_type['name'].en} {year}",
        ),
        "summary": t(
            f"Kumbukumbu za {event_type['name'].sw.lower()} ya mwaka {year}: wanafunzi, "
            "walimu, familia na jamii ya HOCET wakishiriki tukio hili.",
            f"Memories from {event_type['name'].en} {year}: students, teachers, families "
            "and the HOCET community taking part.",
        ),
        "thumbnail": photos[0]["image"],
        "photos": photos,
        "photo_count": len(photos),
    }


def get_event_types():
    return [_event_type_summary(event_type) for event_type in EVENT_TYPES]


def get_event_type(kind_slug):
    return _event_type_summary(_find_event_type(kind_slug))


def get_events_for_type(kind_slug):
    event_type = _find_event_type(kind_slug)
    return [_build_event(event_type, year) for year in event_type["years"]]


def get_event(kind_slug, year):
    event_type = _find_event_type(kind_slug)

    if year not in event_type["years"]:
        raise Http404("Event not found")

    return _build_event(event_type, year)


def get_event_neighbors(kind_slug, year):
    event_type = get_event_type(kind_slug)
    years = event_type["years"]

    if year not in years:
        raise Http404("Event not found")

    index = years.index(year)
    older_year = years[index + 1] if index + 1 < len(years) else None
    newer_year = years[index - 1] if index > 0 else None

    return older_year, newer_year


def _search_text(*parts):
    return " ".join(str(part) for part in parts if part).lower()


def get_event_search_data():
    search_types = []
    search_albums = []

    for event_type in EVENT_TYPES:
        years = event_type["years"]
        name = event_type["name"]
        description = event_type["description"]

        search_types.append(
            {
                "name": str(name),
                "description": str(description),
                "icon": event_type["icon"],
                "url": reverse(
                    "core:gallery_event_type",
                    kwargs={"kind_slug": event_type["slug"]},
                ),
                "album_count": len(years),
                "latest_year": years[0],
                "earliest_year": years[-1],
                "search_text": _search_text(
                    name.sw,
                    name.en,
                    description.sw,
                    description.en,
                    "tukio event aina type",
                ),
            }
        )

        for year in years:
            event = _build_event(event_type, year)
            search_albums.append(
                {
                    "title": str(event["title"]),
                    "kind": str(event["kind"]),
                    "kind_slug": event_type["slug"],
                    "year": year,
                    "url": reverse(
                        "core:gallery_event_detail",
                        kwargs={"kind_slug": event_type["slug"], "year": year},
                    ),
                    "thumbnail": static(event["thumbnail"]),
                    "photo_count": event["photo_count"],
                    "search_text": _search_text(
                        name.sw,
                        name.en,
                        year,
                        f"{name.sw} {year}",
                        f"{name.en} {year}",
                        "album albamu picha photos",
                    ),
                }
            )

    return search_types, search_albums
