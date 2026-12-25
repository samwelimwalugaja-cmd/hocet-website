from django.db import migrations


def replace_placeholders(apps, schema_editor):
    Leader = apps.get_model("core", "Leader")
    Trustee = apps.get_model("core", "Trustee")
    StaffMember = apps.get_model("team", "StaffMember")

    Leader.objects.filter(name__icontains="Placeholder").delete()
    Trustee.objects.filter(name__icontains="Placeholder").delete()

    member = StaffMember.objects.filter(full_name="Samweli Hezekia Mwalugaja").first()
    if member and not Leader.objects.filter(name=member.full_name).exists():
        Leader.objects.create(
            name=member.full_name,
            role="ICT Officer",
            photo=member.photo,
            bio="",
            order=0,
            is_active=True,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0075_aboutpage_text_align_childwelfarepage_text_align_and_more"),
        ("team", "0005_normalise_school_group"),
    ]

    operations = [
        migrations.RunPython(replace_placeholders, migrations.RunPython.noop),
    ]
