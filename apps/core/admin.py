from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .admin_site import hocet_admin_site
from .models import (
    AboutApproach,
    AboutCoreValue,
    AboutPage,
    ChildWelfarePage,
    CommunityOutreachPage,
    ContactMessage,
    EducationSupportPage,
    HealthNutritionPage,
    HeroSlide,
    ImpactStat,
    Leader,
    LegalDocument,
    PartnershipInquiry,
    PurposePage,
    SafeguardingPolicy,
    SuccessStory,
    Trustee,
    User,
    Video,
    VolunteerApplication,
)


@admin.register(User, site=hocet_admin_site)
class HocetUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("HOCET", {"fields": ("role",)}),)
    list_display = ("username", "email", "first_name", "last_name", "role", "is_staff")
    list_filter = UserAdmin.list_filter + ("role",)


@admin.register(ContactMessage, site=hocet_admin_site)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at", "updated_at")
    actions = ("mark_as_read",)

    @admin.action(description="Mark selected messages as read")
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)


@admin.register(HeroSlide, site=hocet_admin_site)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active", "order")
    list_filter = ("is_active",)
    list_editable = ("is_active", "order")
    search_fields = ("title", "alt_text")


class AboutCoreValueInline(admin.TabularInline):
    model = AboutCoreValue
    extra = 0
    fields = ("title", "body", "icon", "order")


class AboutApproachInline(admin.TabularInline):
    model = AboutApproach
    extra = 0
    fields = ("title", "body", "icon", "order")


@admin.register(PurposePage, site=hocet_admin_site)
class PurposePageAdmin(admin.ModelAdmin):
    list_display = ("title", "mission_title")
    fieldsets = (
        ("Hero", {"fields": ("title", "eyebrow", "subtitle", "hero_image", "hero_image_alt")}),
        ("Mission", {"fields": ("mission_title", "mission_text")}),
        (
            "Vision",
            {"fields": ("vision_title", "vision_text", "vision_image", "vision_image_alt")},
        ),
        (
            "Guiding Principles",
            {
                "fields": (
                    "principle_1_title",
                    "principle_1_text",
                    "principle_2_title",
                    "principle_2_text",
                    "principle_3_title",
                    "principle_3_text",
                    "principle_4_title",
                    "principle_4_text",
                )
            },
        ),
        (
            "Our Commitment",
            {
                "fields": (
                    "commitment_title",
                    "commitment_text",
                    "commitment_image",
                    "commitment_image_alt",
                )
            },
        ),
        (
            "Final Call to Action",
            {
                "fields": (
                    "cta_title",
                    "cta_primary_label",
                    "cta_primary_url_name",
                    "cta_secondary_label",
                    "cta_secondary_url_name",
                )
            },
        ),
    )


@admin.register(ChildWelfarePage, site=hocet_admin_site)
class ChildWelfarePageAdmin(admin.ModelAdmin):
    list_display = ("title", "approach_title")


@admin.register(EducationSupportPage, site=hocet_admin_site)
class EducationSupportPageAdmin(admin.ModelAdmin):
    list_display = ("title", "commitment_title")


@admin.register(HealthNutritionPage, site=hocet_admin_site)
class HealthNutritionPageAdmin(admin.ModelAdmin):
    list_display = ("title", "commitment_title")


@admin.register(CommunityOutreachPage, site=hocet_admin_site)
class CommunityOutreachPageAdmin(admin.ModelAdmin):
    list_display = ("title", "commitment_title")


@admin.register(VolunteerApplication, site=hocet_admin_site)
class VolunteerApplicationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "area_of_interest", "is_read", "created_at")
    list_editable = ("is_read",)
    list_filter = ("area_of_interest", "is_read")
    search_fields = ("full_name", "email", "skills_experience", "motivation")


@admin.register(Leader, site=hocet_admin_site)
class LeaderAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "role", "bio")


@admin.register(Trustee, site=hocet_admin_site)
class TrusteeAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "role", "bio")


@admin.register(LegalDocument, site=hocet_admin_site)
class LegalDocumentAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "order")
    list_editable = ("status", "order")
    list_filter = ("status",)
    search_fields = ("name",)


@admin.register(SafeguardingPolicy, site=hocet_admin_site)
class SafeguardingPolicyAdmin(admin.ModelAdmin):
    list_display = ("title", "last_updated", "is_active")
    list_filter = ("is_active",)


@admin.register(PartnershipInquiry, site=hocet_admin_site)
class PartnershipInquiryAdmin(admin.ModelAdmin):
    list_display = ("full_name", "organization_name", "partnership_type", "is_read", "created_at")
    list_editable = ("is_read",)
    list_filter = ("partnership_type", "is_read")
    search_fields = ("full_name", "organization_name", "email")


@admin.register(SuccessStory, site=hocet_admin_site)
class SuccessStoryAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "is_featured", "published_at")
    list_editable = ("status", "is_featured")
    list_filter = ("category", "status", "is_featured")
    search_fields = ("title", "summary", "content")
    prepopulated_fields = {}


@admin.register(ImpactStat, site=hocet_admin_site)
class ImpactStatAdmin(admin.ModelAdmin):
    list_display = ("label", "value", "order", "is_active")
    list_editable = ("value", "order", "is_active")


@admin.register(Video, site=hocet_admin_site)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "duration", "publish_date", "order", "is_active")
    list_editable = ("category", "status", "order", "is_active")
    list_filter = ("category", "status")


@admin.register(AboutPage, site=hocet_admin_site)
class AboutPageAdmin(admin.ModelAdmin):
    list_display = ("title", "cta_title")
    inlines = (AboutCoreValueInline, AboutApproachInline)
    fieldsets = (
        ("Hero", {"fields": ("title", "eyebrow", "subtitle", "hero_image", "hero_image_alt")}),
        (
            "Our Story",
            {
                "fields": (
                    "story_eyebrow",
                    "story_heading",
                    "story_lead",
                    "milestone_2002_year",
                    "milestone_2002_title",
                    "milestone_2002_body",
                    "milestone_2007_year",
                    "milestone_2007_title",
                    "milestone_2007_body",
                )
            },
        ),
        (
            "Who We Are",
            {
                "fields": (
                    "who_eyebrow",
                    "who_heading",
                    "who_about_title",
                    "who_about_body",
                    "who_responsibility_title",
                    "who_responsibility_body",
                )
            },
        ),
        (
            "Vision, Mission & Core Values",
            {
                "fields": (
                    "vision_title",
                    "vision_body",
                    "mission_title",
                    "mission_body",
                    "values_eyebrow",
                    "values_heading",
                )
            },
        ),
        ("Our Approach", {"fields": ("approach_eyebrow", "approach_heading")}),
        (
            "HOCET Secondary School",
            {
                "fields": (
                    "school_eyebrow",
                    "school_heading",
                    "school_body",
                    "school_button_label",
                    "school_url_name",
                )
            },
        ),
        (
            "Final Call to Action",
            {
                "fields": (
                    "cta_title",
                    "cta_body",
                    "cta_primary_label",
                    "cta_primary_url_name",
                    "cta_secondary_label",
                    "cta_secondary_url_name",
                )
            },
        ),
    )
