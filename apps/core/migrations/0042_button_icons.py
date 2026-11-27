from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0041_footer_hocet_colour"),
    ]

    operations = [
        migrations.AddField(
            model_name="custompagecta",
            name="button1_icon",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        migrations.AddField(
            model_name="custompagecta",
            name="button2_icon",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        migrations.AddField(
            model_name="custompagecta",
            name="button3_icon",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        migrations.AddField(
            model_name="custompagecta",
            name="button4_icon",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        migrations.AddField(
            model_name="custompagesection",
            name="button_icon",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        migrations.AddField(
            model_name="custompagesection",
            name="button2_icon",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        *[
            migrations.AddField(
                model_name="custompagesection",
                name="card_button_icon_%d" % index,
                field=models.CharField(blank=True, default="", max_length=40),
            )
            for index in range(1, 7)
        ],
        migrations.AlterField(
            model_name="sitesettings",
            name="footer_bg_color",
            field=models.CharField(default="#0580c7", max_length=7),
        ),
    ]
