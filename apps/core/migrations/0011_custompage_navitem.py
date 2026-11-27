from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0010_pagecontentoverride"),
    ]

    operations = [
        migrations.CreateModel(
            name="CustomPage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("slug", models.SlugField(max_length=160, unique=True)),
                ("eyebrow", models.CharField(blank=True, max_length=120)),
                ("subtitle", models.TextField(blank=True)),
                ("hero_image", models.ImageField(blank=True, upload_to="pages/")),
                ("hero_image_alt", models.CharField(blank=True, max_length=220)),
                ("body", models.TextField(blank=True)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("published", "Published")], default="published", max_length=12)),
                ("show_in_nav", models.BooleanField(default=False)),
                ("nav_menu", models.CharField(choices=[("none", "Not in menu"), ("about", "About dropdown"), ("programs", "Programs dropdown"), ("projects", "Projects dropdown"), ("gallery", "Gallery dropdown"), ("involved", "Get Involved dropdown")], default="none", max_length=20)),
                ("nav_label", models.CharField(blank=True, max_length=120)),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["order", "title"]},
        ),
        migrations.CreateModel(
            name="NavItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("label", models.CharField(max_length=120)),
                ("menu", models.CharField(choices=[("none", "Not in menu"), ("about", "About dropdown"), ("programs", "Programs dropdown"), ("projects", "Projects dropdown"), ("gallery", "Gallery dropdown"), ("involved", "Get Involved dropdown")], max_length=20)),
                ("url", models.CharField(blank=True, max_length=300)),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
                ("page", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="nav_items", to="core.custompage")),
            ],
            options={"ordering": ["menu", "order", "label"]},
        ),
    ]
