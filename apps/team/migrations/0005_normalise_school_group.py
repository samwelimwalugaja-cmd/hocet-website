from django.db import migrations


def normalise_school_group(apps, schema_editor):
    StaffMember = apps.get_model("team", "StaffMember")
    StaffMember.objects.filter(group="HOCET Secondary").update(
        group="school_leadership"
    )


class Migration(migrations.Migration):

    dependencies = [
        ("team", "0004_staffmember_role_en"),
    ]

    operations = [
        migrations.RunPython(normalise_school_group, migrations.RunPython.noop),
    ]
