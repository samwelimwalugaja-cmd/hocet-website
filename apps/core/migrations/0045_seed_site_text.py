from django.db import migrations

SEED = [
    ("home.brand", "HOCET", "HOCET", "Website", "Brand word used on the home page"),
    ("home.school_brand", "HOCET Secondary School", "HOCET Secondary School", "Website", "School name label on the home page"),
    ("home.explore_school", "Explore Our School", "Explore Our School", "Website", "Home page school link"),
    ("work.explore", "Explore Program", "Explore Program", "Website", "Program card link"),
    ("transparency.view_reports", "View reports", "View reports", "Website", "Transparency category links"),
    ("transparency.view_documents", "View documents", "View documents", "Website", "Transparency governance link"),
    ("transparency.all", "All", "All", "Website", "Transparency filter label"),
    ("content.view_all", "View all", "View all", "Website", "Generic view-all link"),
    ("child_protection.concern", "If you are concerned about a child's safety or well-being, it is important to report the concern through the institution's approved safeguarding channels.", "If you are concerned about a child's safety or well-being, it is important to report the concern through the institution's approved safeguarding channels.", "Child Protection", "Reporting concerns paragraph"),
    ("legal.commitment", "HOCET is committed to maintaining its institutional records and conducting its activities with integrity, responsibility and accountability.", "HOCET is committed to maintaining its institutional records and conducting its activities with integrity, responsibility and accountability.", "Legal", "Transparency paragraph"),
    ("legal.enquiries", "For official registration enquiries or institutional verification, please contact HOCET through its official communication channels.", "For official registration enquiries or institutional verification, please contact HOCET through its official communication channels.", "Legal", "Verification paragraph"),
    ("contact.address", "Hananasif, Kinondoni · Dar es Salaam, Tanzania", "Hananasif, Kinondoni · Dar es Salaam, Tanzania", "Contact", "Physical address"),
    ("nav.home", "Home", "Home", "Navigation", "Mobile menu home link"),
    ("team.since", "Since", "Since", "Team", "Label before the year a staff member joined"),
    ("payment.mpesa_network", "M-PESA · Vodacom", "M-PESA · Vodacom", "Payments", "Mobile money provider label"),
    ("payment.mpesa_number", "+255 754 123 456", "+255 754 123 456", "Payments", "Mobile money number shown and copied by the website"),
    ("donation.amount_1", "20,000", "20,000", "Donations", "First preset donation amount"),
    ("donation.amount_2", "50,000", "50,000", "Donations", "Second preset donation amount"),
    ("donation.amount_3", "100,000", "100,000", "Donations", "Third preset donation amount"),
    ("donation.amount_4", "250,000", "250,000", "Donations", "Fourth preset donation amount"),
    ("error.403_title", "Access denied | HOCET", "Access denied | HOCET", "Errors", "Browser tab title on the access denied page"),
    ("error.403_heading", "Access denied", "Access denied", "Errors", "Access denied heading"),
    ("error.403_message", "You do not have permission to open or change this page. Please sign in with a staff account, or contact the site administrator if you believe this is a mistake.", "You do not have permission to open or change this page. Please sign in with a staff account, or contact the site administrator if you believe this is a mistake.", "Errors", "Access denied paragraph"),
    ("error.403_signin", "Staff sign in", "Staff sign in", "Errors", "Sign in button on the access denied page"),
    ("error.403_back", "Back to website", "Back to website", "Errors", "Back button on the access denied page"),
]


def seed(apps, schema_editor):
    SiteText = apps.get_model("core", "SiteText")
    for key, sw, en, group, note in SEED:
        SiteText.objects.get_or_create(
            key=key,
            defaults={"sw": sw, "en": en, "group": group, "note": note},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0044_page_section_order"),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
