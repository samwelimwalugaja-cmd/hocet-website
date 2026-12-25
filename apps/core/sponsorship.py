"""Content for the child sponsorship pages."""

from .content import t


def _pexels(photo_id, width=1200):
    return (
        f"https://images.pexels.com/photos/{photo_id}/pexels-photo-{photo_id}.jpeg"
        f"?auto=compress&cs=tinysrgb&w={width}"
    )


CHILD_NEEDS = [
    {
        "icon": "book",
        "title": t("Ada na vifaa", "Fees and materials"),
        "body": t(
            "Sare, vitabu, madaftari na vifaa vya maabara.",
            "Uniform, books, notebooks and laboratory materials.",
        ),
    },
    {
        "icon": "health",
        "title": t("Chakula cha mchana", "Daily lunch"),
        "body": t(
            "Mlo wa lishe kila siku ya shule ili asome kwa nguvu.",
            "A nutritious meal every school day so the child can learn well.",
        ),
    },
    {
        "icon": "heart",
        "title": t("Huduma za afya", "Health care"),
        "body": t(
            "Uchunguzi, dawa na ushauri wa afya ya mtoto.",
            "Check-ups, medicine and child health guidance.",
        ),
    },
    {
        "icon": "users",
        "title": t("Malezi na ushauri", "Care and mentoring"),
        "body": t(
            "Msaada wa kijamii na ufuatiliaji wa maendeleo kila robo mwaka.",
            "Social support and progress follow-up every quarter.",
        ),
    },
]

MONTHLY_AMOUNT = 50000
ANNUAL_AMOUNT = 600000


def _child(
    *,
    slug,
    full_name,
    name,
    initial,
    age,
    class_level,
    school,
    joined,
    location,
    card_summary,
    quote,
    dream,
    before_photo,
    after_photo,
    before_alt,
    after_alt,
    before_label,
    after_label,
    before_caption,
    after_caption,
    story_heading,
    story,
):
    return {
        "slug": slug,
        "name": t(full_name, full_name),
        "short_name": t(name, name),
        "initial": initial,
        "age": age,
        "class_level": t(class_level[0], class_level[1]),
        "school": t(school[0], school[1]),
        "joined": joined,
        "location": t(location[0], location[1]),
        "image": _pexels(after_photo),
        "image_alt": t(after_alt[0], after_alt[1]),
        "before_image": _pexels(before_photo),
        "after_image": _pexels(after_photo),
        "before_alt": t(before_alt[0], before_alt[1]),
        "after_alt": t(after_alt[0], after_alt[1]),
        "before_label": t(before_label[0], before_label[1]),
        "after_label": t(after_label[0], after_label[1]),
        "before_caption": t(before_caption[0], before_caption[1]),
        "after_caption": t(after_caption[0], after_caption[1]),
        "card_summary": t(card_summary[0], card_summary[1]),
        "dream": t(dream[0], dream[1]),
        "result": t(after_caption[0], after_caption[1]),
        "quote": t(quote[0], quote[1]),
        "hero_before": t("Mpe", "Give"),
        "hero_after": t("nafasi ya kufika mbali", "the chance to go further"),
        "hero_note": t(
            "TZS 50,000 kwa mwezi · Elimu, chakula, afya na malezi",
            "TZS 50,000 per month · Education, food, health and care",
        ),
        "sponsor_cta": t("Mfadhili %s Sasa" % name, "Sponsor %s Now" % name),
        "story_cta": t("Soma hadithi yake", "Read their story"),
        "story_eyebrow": t("Hadithi ya %s" % name, "%s's Story" % name),
        "story_heading": t(story_heading[0], story_heading[1]),
        "story": [
            t(paragraph[0], paragraph[1])
            for paragraph in story
        ],
        "facts": [
            {
                "label": t("Anaishi", "Lives"),
                "value": t(location[0], location[1]),
            },
            {
                "label": t("Shule", "School"),
                "value": t(school[0], school[1]),
            },
            {
                "label": t("Ndoto", "Dream"),
                "value": t(dream[0], dream[1]),
            },
            {
                "label": t("Ufadhili", "Sponsorship"),
                "value": t("TZS 50,000 / mwezi", "TZS 50,000 / month"),
            },
        ],
        "needs": CHILD_NEEDS,
        "monthly_amount": MONTHLY_AMOUNT,
        "annual_amount": ANNUAL_AMOUNT,
        "monthly_amount_display": f"{MONTHLY_AMOUNT:,.0f}",
        "annual_amount_display": f"{ANNUAL_AMOUNT:,.0f}",
        "display_name": t(full_name, full_name),
        "age_label": t(f"{age} years", f"{age} years"),
    }


SPONSORSHIP = {
    "children": [
        _child(
            slug="neema",
            full_name="Neema John Mwalusamba",
            name="Neema",
            initial="N",
            age="16",
            class_level=("Kidato cha Pili", "Form Two"),
            school=("Shule ya Sekondari HOCET", "HOCET Secondary School"),
            joined="2022",
            location=("Mwananyamala, Dar es Salaam", "Mwananyamala, Dar es Salaam"),
            card_summary=(
                "Anasomea kuwa daktari na anaongoza klabu ya sayansi shuleni.",
                "Studying to become a doctor and leading the school science club.",
            ),
            quote=(
                "Sikuwahi kufikiria ningeweza kusoma kwa amani. Sasa naota kuwa daktari.",
                "I never thought I could study in peace. Now I dream of becoming a doctor.",
            ),
            dream=("Kuwa daktari", "To become a doctor"),
            before_photo=8054617,
            after_photo=32443803,
            before_alt=(
                "Msichana mdogo akiwa na msaada wa chakula",
                "A young girl holding food supplies",
            ),
            after_alt=(
                "Mwanafunzi wa kike katika sare ya shule akitabasamu",
                "A smiling female student in a school uniform",
            ),
            before_label=("Kabla · 2022", "Before · 2022"),
            after_label=("Sasa · 2026", "Now · 2026"),
            before_caption=(
                "Siku nyingi zilipita bila mlo kamili au kalamu ya kuandikia.",
                "Many days passed without a full meal or a pen to write with.",
            ),
            after_caption=(
                "Neema sasa ni mmoja wa wanafunzi bora wa Kidato cha Pili.",
                "Neema is now one of the top Form Two students.",
            ),
            story_heading=("Kutoka hofu hadi matumaini", "From fear to hope"),
            story=[
                (
                    "Neema alijiunga na HOCET mwaka 2022 akiwa na miaka 14. Baada ya mama yake kufariki, alihamia kwa bibi yake huko Mwananyamala. Mara nyingi alikosa kifaa cha shule, na siku zilipita bila mlo wa mchana.",
                    "Neema joined HOCET in 2022 at the age of 14. After her mother passed away, she moved in with her grandmother in Mwananyamala. She often lacked school materials, and some days passed without lunch.",
                ),
                (
                    "Ufadhili wa TZS 50,000 kwa mwezi ulimwezesha kupata sare, vitabu, chakula cha mchana na huduma za afya. Pamoja na msaada wa walimu na walezi, Neema alianza kupanda darasani.",
                    "A monthly sponsorship of TZS 50,000 gave her a uniform, books, lunch and health care. With support from teachers and caregivers, Neema began to climb in class.",
                ),
                (
                    "Leo, Neema ni mmoja wa wanafunzi bora wa Kidato cha Pili. Anaongoza klabu ya sayansi na ana ndoto ya kuwa daktari. Ufadhili wa kudumu ndio unaofanya safari hii iwezekane.",
                    "Today, Neema is one of the top Form Two students. She leads the science club and dreams of becoming a doctor. Steady sponsorship is what makes this journey possible.",
                ),
            ],
        ),
        _child(
            slug="baraka",
            full_name="Baraka Joseph Mtenga",
            name="Baraka",
            initial="B",
            age="13",
            class_level=("Darasa la Saba", "Standard Seven"),
            school=("Shule ya Msingi Hananasif", "Hananasif Primary School"),
            joined="2024",
            location=("Mwananyamala, Dar es Salaam", "Mwananyamala, Dar es Salaam"),
            card_summary=(
                "Anapenda hesabu na ana ndoto ya kuwa mhandisi wa umeme.",
                "Loves mathematics and dreams of becoming an electrical engineer.",
            ),
            quote=(
                "Nikiwa na vitabu na nafasi ya kusoma, naweza kuwa mhandisi wa umeme.",
                "With books and a chance to study, I can become an electrical engineer.",
            ),
            dream=("Kuwa mhandisi", "To become an engineer"),
            before_photo=34728334,
            after_photo=5905497,
            before_alt=(
                "Watoto wawili wakishirikiana mlo nje",
                "Two boys sharing a meal outdoors",
            ),
            after_alt=(
                "Mvulana mcheshi katika sare ya shule",
                "A cheerful boy in a school uniform",
            ),
            before_label=("Kabla · 2024", "Before · 2024"),
            after_label=("Sasa · 2026", "Now · 2026"),
            before_caption=(
                "Alipoteza malezi ya wazazi na alikosa vifaa vya kujifunzia.",
                "He lost parental care and lacked learning materials.",
            ),
            after_caption=(
                "Baraka sasa anasoma kwa utulivu na anasaidia wenzake hesabu.",
                "Baraka now studies with peace of mind and helps classmates with maths.",
            ),
            story_heading=("Nafasi ya pili ya kusoma", "A second chance to learn"),
            story=[
                (
                    "Baraka alijiunga na HOCET mwaka 2024 baada ya kupoteza malezi ya wazazi. Alikuwa akikosa vitabu na mara nyingi alibaki nyumbani wakati wenzake wakienda shule.",
                    "Baraka joined HOCET in 2024 after losing parental care. He often lacked books and stayed home while his classmates went to school.",
                ),
                (
                    "Ufadhili unamwezesha kupata sare, vitabu, chakula na msaada wa ziada wa masomo. Mwalimu wake anasema ni mmoja wa wanafunzi wanaopenda hesabu zaidi darasani.",
                    "Sponsorship provides his uniform, books, meals and extra learning support. His teacher says he is one of the most enthusiastic mathematics learners in class.",
                ),
            ],
        ),
        _child(
            slug="zawadi",
            full_name="Zawadi Grace Mchome",
            name="Zawadi",
            initial="Z",
            age="11",
            class_level=("Darasa la Tano", "Standard Five"),
            school=("Shule ya Msingi Hananasif", "Hananasif Primary School"),
            joined="2023",
            location=("Hananasif, Kinondoni", "Hananasif, Kinondoni"),
            card_summary=(
                "Ana kipaji cha sanaa na anataka kuwa mwalimu wa sanaa.",
                "Has a gift for art and wants to become an art teacher.",
            ),
            quote=(
                "Nikiwa na kalamu na daftari, naweza kuchora ndoto zangu.",
                "With a pencil and a notebook, I can draw my dreams.",
            ),
            dream=("Kuwa mwalimu wa sanaa", "To become an art teacher"),
            before_photo=34211744,
            after_photo=14164910,
            before_alt=(
                "Wasichana wa shule wakiwa darasani",
                "Schoolgirls in a classroom",
            ),
            after_alt=(
                "Msichana mcheshi katika sare ya shule",
                "A cheerful girl in a school uniform",
            ),
            before_label=("Kabla · 2023", "Before · 2023"),
            after_label=("Sasa · 2026", "Now · 2026"),
            before_caption=(
                "Hakuwa na vifaa vya kuchorea wala sare ya kudumu ya shule.",
                "She had no art materials and no lasting school uniform.",
            ),
            after_caption=(
                "Zawadi sasa anachora kila siku na kushiriki mashindano ya sanaa.",
                "Zawadi now draws every day and takes part in art competitions.",
            ),
            story_heading=("Rangi mpya ya matumaini", "A new colour of hope"),
            story=[
                (
                    "Zawadi alijiunga na HOCET akiwa na miaka nane. Alipenda kuchora lakini hakuwa na daftari la kutosha wala kalamu za rangi. Mara nyingi alifuta michoro yake ili kutumia karatasi tena.",
                    "Zawadi joined HOCET at the age of eight. She loved drawing but never had enough paper or coloured pencils. She often erased her drawings so she could use the same page again.",
                ),
                (
                    "Ufadhili umempa vifaa vya sanaa, sare na chakula cha kila siku. Mwalimu wake anasema michoro yake inaonyesha matumaini na ubunifu mkubwa.",
                    "Sponsorship has given her art materials, a uniform and daily meals. Her teacher says her drawings show hope and great creativity.",
                ),
            ],
        ),
        _child(
            slug="joseph",
            full_name="Joseph Peter Mwangi",
            name="Joseph",
            initial="J",
            age="15",
            class_level=("Kidato cha Kwanza", "Form One"),
            school=("Shule ya Sekondari HOCET", "HOCET Secondary School"),
            joined="2025",
            location=("Mwananyamala, Dar es Salaam", "Mwananyamala, Dar es Salaam"),
            card_summary=(
                "Amepata nafasi ya kuanza sekondari na ana ndoto ya kuwa mhasibu.",
                "Has started secondary school and dreams of becoming an accountant.",
            ),
            quote=(
                "Shule imenifungulia mlango wa mustakabali ambao sikuwahi kuuona.",
                "School has opened a door to a future I never imagined.",
            ),
            dream=("Kuwa mhasibu", "To become an accountant"),
            before_photo=36830932,
            after_photo=15851597,
            before_alt=(
                "Wanafunzi wa sekondari wakiwa darasani",
                "Secondary students in a classroom",
            ),
            after_alt=(
                "Mvulana mwenye sura ya utulivu",
                "A calm portrait of a boy",
            ),
            before_label=("Kabla · 2025", "Before · 2025"),
            after_label=("Sasa · 2026", "Now · 2026"),
            before_caption=(
                "Alikosa nafasi ya kuanza sekondari kwa sababu ya gharama.",
                "He missed the chance to start secondary school because of costs.",
            ),
            after_caption=(
                "Joseph sasa anasoma Kidato cha Kwanza na kujifunza uhasibu.",
                "Joseph is now in Form One and learning accounting.",
            ),
            story_heading=("Sekondari ilikuwa ndoto, sasa ni safari", "Secondary school was a dream, now it is a journey"),
            story=[
                (
                    "Joseph alimaliza darasa la saba mwaka 2024 lakini hakuanza sekondari kwa sababu familia yake haikuweza kugharamia ada na vifaa. Alihisi ndoto yake ya kusoma imeishia hapo.",
                    "Joseph finished Standard Seven in 2024 but did not start secondary school because his family could not afford fees and materials. He felt his dream of studying had ended.",
                ),
                (
                    "Ufadhili wa HOCET ulimpa nafasi ya kujiunga Kidato cha Kwanza mwaka 2025. Sasa anasoma kwa bidii, anapenda hesabu na ana ndoto ya kuwa mhasibu.",
                    "HOCET sponsorship gave him the chance to join Form One in 2025. He now studies hard, enjoys mathematics and dreams of becoming an accountant.",
                ),
            ],
        ),
        _child(
            slug="rehema",
            full_name="Rehema Amina Hassan",
            name="Rehema",
            initial="R",
            age="9",
            class_level=("Darasa la Tatu", "Standard Three"),
            school=("Shule ya Msingi Hananasif", "Hananasif Primary School"),
            joined="2024",
            location=("Kigogo, Kinondoni", "Kigogo, Kinondoni"),
            card_summary=(
                "Anapenda kusoma hadithi na anataka kuwa daktari wa watoto.",
                "Loves reading stories and wants to become a children's doctor.",
            ),
            quote=(
                "Kila hadithi ninayosoma inanifundisha kuwa na matumaini zaidi.",
                "Every story I read teaches me to have more hope.",
            ),
            dream=("Kuwa daktari wa watoto", "To become a children's doctor"),
            before_photo=5896948,
            after_photo=5896500,
            before_alt=(
                "Msichana mdogo akiwa na kitabu cha shule",
                "A young girl holding a school textbook",
            ),
            after_alt=(
                "Msichana mcheshi akiwa na begi la shule",
                "A happy girl with a school backpack",
            ),
            before_label=("Kabla · 2024", "Before · 2024"),
            after_label=("Sasa · 2026", "Now · 2026"),
            before_caption=(
                "Alishindwa mara kwa mara kuhudhuria masomo kwa ukosefu wa vifaa.",
                "She often missed lessons because she lacked school materials.",
            ),
            after_caption=(
                "Rehema sasa anahudhuria shule kila siku na kupenda kusoma.",
                "Rehema now attends school every day and loves reading.",
            ),
            story_heading=("Hadithi ndogo zenye matumaini makubwa", "Small stories with big hope"),
            story=[
                (
                    "Rehema ni mtoto mdogo mwenye shauku kubwa ya kujifunza. Kabla ya ufadhili, alikosa vitabu na begi la shule, hivyo hakuweza kuhudhuria masomo kwa utaratibu.",
                    "Rehema is a young child with a great passion for learning. Before sponsorship, she lacked books and a school bag, so she could not attend lessons consistently.",
                ),
                (
                    "Sasa ana vifaa vyote anavyohitaji, chakula cha mchana na msaada wa ziada wa kusoma. Anapenda hadithi na ana ndoto ya kuwa daktari wa watoto.",
                    "She now has all the materials she needs, lunch and extra reading support. She loves stories and dreams of becoming a children's doctor.",
                ),
            ],
        ),
        _child(
            slug="amani",
            full_name="Amani David Msuya",
            name="Amani",
            initial="A",
            age="12",
            class_level=("Darasa la Sita", "Standard Six"),
            school=("Shule ya Msingi Hananasif", "Hananasif Primary School"),
            joined="2023",
            location=("Mwananyamala, Dar es Salaam", "Mwananyamala, Dar es Salaam"),
            card_summary=(
                "Anapenda sayansi na ana ndoto ya kuwa rubani.",
                "Loves science and dreams of becoming a pilot.",
            ),
            quote=(
                "Nikiwa na nafasi ya kusoma, naweza kufikia anga la ndoto zangu.",
                "With a chance to study, I can reach the sky of my dreams.",
            ),
            dream=("Kuwa rubani", "To become a pilot"),
            before_photo=28593055,
            after_photo=24827775,
            before_alt=(
                "Watoto wakijifunza pamoja darasani",
                "Children learning together in a classroom",
            ),
            after_alt=(
                "Mvulana mcheshi katika sare ya shule",
                "A joyful boy in a school uniform",
            ),
            before_label=("Kabla · 2023", "Before · 2023"),
            after_label=("Sasa · 2026", "Now · 2026"),
            before_caption=(
                "Alihangaika kupata vifaa vya sayansi na sare ya shule.",
                "He struggled to get science materials and a school uniform.",
            ),
            after_caption=(
                "Amani sasa anashiriki kwa furaha na kujifunza sayansi kila siku.",
                "Amani now takes part joyfully and learns science every day.",
            ),
            story_heading=("Kufikia anga la ndoto", "Reaching the sky of his dreams"),
            story=[
                (
                    "Amani alipenda kujua jinsi vitu vinavyofanya kazi tangu akiwa mdogo. Alikosa vifaa vya sayansi na mara nyingi alishindwa kushiriki majaribio darasani.",
                    "Amani has loved finding out how things work since he was young. He lacked science materials and often could not take part in classroom experiments.",
                ),
                (
                    "Ufadhili umemwezesha kupata vifaa, sare, chakula na nafasi ya kushiriki masomo kwa ukamilifu. Anasoma kwa bidii na ana ndoto ya kuwa rubani.",
                    "Sponsorship has given him materials, a uniform, meals and the chance to take part fully in lessons. He studies hard and dreams of becoming a pilot.",
                ),
            ],
        ),
    ],
    "listing": {
        "eyebrow": t("Watoto Wanaosubiri", "Children Waiting"),
        "heading": t(
            "Chagua mtoto unayetaka kumfadhili",
            "Choose a child you would like to sponsor",
        ),
        "lead": t(
            "Kila mtoto ana hadithi yake, ndoto yake na mahitaji yake. Ufadhili wa TZS 50,000 kwa mwezi unampa elimu, chakula, afya na malezi.",
            "Every child has a story, a dream and unique needs. A monthly gift of TZS 50,000 gives them education, food, health care and nurturing care.",
        ),
        "note": t(
            "Watoto wote walioonyeshwa hapa wanahitaji mfadhili wa kudumu. Unaweza kuanza leo na kusitisha muda wowote.",
            "All children shown here need a steady sponsor. You can start today and stop at any time.",
        ),
        "details_cta": t("Soma Historia", "Read Story"),
        "sponsor_cta": t("Changia Sasa", "Donate Now"),
        "monthly_suffix": t("kwa mwezi", "per month"),
        "dream_label": t("Ndoto", "Dream"),
        "waiting_label": t("Anasubiri mfadhili", "Waiting for a sponsor"),
        "count_suffix": t("watoto wanaosubiri", "children waiting"),
        "other_heading": t("Watoto wengine", "Other children"),
        "back_to_children": t("Rudi kwenye orodha ya watoto", "Back to all children"),
    },
    "impact": {
        "eyebrow": t("Ufadhili kwa Vitendo", "Sponsorship in Action"),
        "heading": t("Mchango mmoja, mabadiliko mengi", "One gift, many changes"),
        "lead": t(
            "Ufadhili wa TZS 50,000 kwa mwezi unagusa kila kona ya maisha ya mtoto.",
            "A monthly gift of TZS 50,000 touches every part of a child's life.",
        ),
        "items": [
            {
                "icon": "graduation",
                "title": t("Elimu inaendelea", "Education continues"),
                "body": t(
                    "Ada, sare, vitabu na vifaa vya kujifunzia vinapatikana bila kukatizwa.",
                    "Fees, uniforms, books and learning materials are provided without interruption.",
                ),
            },
            {
                "icon": "health",
                "title": t("Afya inalindwa", "Health is protected"),
                "body": t(
                    "Chakula cha lishe na huduma za afya vinamwezesha mtoto kukua vizuri.",
                    "Nutritious food and health care help the child grow well.",
                ),
            },
            {
                "icon": "home",
                "title": t("Malazi salama", "Safe shelter"),
                "body": t(
                    "Mazingira ya malezi yenye usalama, heshima na upendo.",
                    "A caring environment built on safety, dignity and love.",
                ),
            },
            {
                "icon": "lightbulb",
                "title": t("Ndoto zinaota", "Dreams take root"),
                "body": t(
                    "Ushauri na ujuzi wa maisha humsaidia mtoto kujenga maisha ya kesho.",
                    "Mentoring and life skills help the child build a future.",
                ),
            },
        ],
    },
    "testimonials_section": {
        "eyebrow": t("Sauti za Waliobadilika", "Voices of Change"),
        "heading": t(
            "Hadithi za wale walioona mabadiliko",
            "Stories from those who saw change",
        ),
    },
    "needs_section": {
        "eyebrow": t("Ndani ya Ufadhili", "Inside Sponsorship"),
        "heading": t(
            "TZS 50,000 inagusa maisha kwa namna hizi",
            "TZS 50,000 touches life in these ways",
        ),
    },
    "testimonials": [
        {
            "initials": "N",
            "name": t("Neema", "Neema"),
            "role": t("Mwanafunzi, Kidato cha Pili", "Form Two student"),
            "quote": t(
                "Kabla sikuwa na matumaini. Sasa ninajua kwamba ndoto yangu ya kuwa daktari inaweza kutimia.",
                "Before, I had no hope. Now I know my dream of becoming a doctor can come true.",
            ),
        },
        {
            "initials": "A",
            "name": t("Mama Asha", "Mama Asha"),
            "role": t("Bibi wa Neema", "Neema's grandmother"),
            "quote": t(
                "Nilikuwa na wasiwasi kila siku kuhusu chakula na shule ya Neema. HOCET ilileta utulivu kwenye nyumba yetu.",
                "I worried every day about Neema's food and school. HOCET brought calm to our home.",
            ),
        },
        {
            "initials": "BM",
            "name": t("Familia ya Mushi", "The Mushi Family"),
            "role": t("Wadhamini tangu 2019", "Sponsors since 2019"),
            "quote": t(
                "Tunaona maendeleo ya mtoto tunayemfadhili kila mwaka. Tunajua mchango wetu unagusa maisha halisi.",
                "We see the child we sponsor grow every year. We know our gift touches a real life.",
            ),
        },
    ],
    "steps": {
        "eyebrow": t("Jinsi Inavyofanya Kazi", "How It Works"),
        "heading": t("Anza ufadhili kwa hatua tatu", "Start sponsoring in three steps"),
        "items": [
            {
                "number": "01",
                "title": t("Chagua mtoto na kiasi", "Choose a child and amount"),
                "body": t(
                    "Chagua mtoto, kiasi cha mchango na kama unataka kuchangia kila mwezi.",
                    "Choose a child, a gift amount and whether you want to give every month.",
                ),
            },
            {
                "number": "02",
                "title": t("Jaza fomu ya malipo", "Complete the payment form"),
                "body": t(
                    "Chagua mobile money, benki, kadi au PayPal na upate maelekezo ya malipo.",
                    "Choose mobile money, bank, card or PayPal and get payment instructions.",
                ),
            },
            {
                "number": "03",
                "title": t("Pokea taarifa", "Receive updates"),
                "body": t(
                    "Tutakutumia risiti na taarifa za maendeleo ya mtoto kila robo mwaka.",
                    "We will send a receipt and updates on the child's progress every quarter.",
                ),
            },
        ],
    },
    "cta": {
        "eyebrow": t("Anza Leo", "Start Today"),
        "title": t("Mpe mtoto nafasi ya kufika mbali", "Give a child the chance to go further"),
        "body": t(
            "Ufadhili wa TZS 50,000 kwa mwezi unatosha kumpa mtoto elimu, chakula, afya na malezi. Mchango wako unabadilisha maisha yake moja kwa moja.",
            "A monthly gift of TZS 50,000 is enough to give a child education, food, health care and nurturing care. Your gift changes their life directly.",
        ),
        "monthly_label": t("Fadhili kwa Mwezi", "Sponsor Monthly"),
        "monthly_amount": "50,000",
        "per_month": t("kwa mwezi", "per month"),
        "annual_label": t("Fadhili Mwaka Mzima", "Sponsor for a Year"),
        "annual_amount": "600,000",
        "points": [
            t("Elimu, chakula, afya na malezi", "Education, food, health and care"),
            t("Taarifa za maendeleo kila robo mwaka", "Progress updates every quarter"),
            t("Unaweza kubadilisha au kusitisha muda wowote", "You can change or stop at any time"),
        ],
        "note": t(
            "Unaweza kubadilisha kiasi au kusitisha muda wowote. Tutakutumia risiti na taarifa za maendeleo.",
            "You can change the amount or stop at any time. We will send a receipt and progress updates.",
        ),
        "other_title": t(
            "Unataka kumfadhili mtoto zaidi ya mmoja?",
            "Would you like to sponsor more than one child?",
        ),
        "other_body": t(
            "Tuna watoto wengine wengi wanaosubiri msaada. Wasiliana nasi tukuunganishe nao.",
            "Many other children are waiting for support. Contact us and we will connect you.",
        ),
        "other_label": t("Wasiliana Nasi", "Contact Us"),
    },
}


def get_child(slug):
    if not slug:
        return None
    return next(
        (child for child in SPONSORSHIP["children"] if child["slug"] == slug),
        None,
    )
