from django import forms

from .content import t
from .models import (
    ContactFormField,
    ContactMessage,
    PartnershipInquiry,
    VolunteerApplication,
)

INPUT_CLASSES = (
    "block w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm "
    "text-ink shadow-sm outline-none transition-colors placeholder:text-slate-400 "
    "focus:border-hocet focus:ring-2 focus:ring-hocet/20"
)

TEXTAREA_CLASSES = INPUT_CLASSES + " min-h-36 resize-y"


CONTACT_CORE_KEYS = ("name", "email", "phone", "subject", "message")

DEFAULT_CONTACT_FIELDS = [
    {
        "key": "name",
        "label": "Full Name",
        "placeholder": "Your name",
        "field_type": "text",
        "is_required": True,
    },
    {
        "key": "email",
        "label": "Email",
        "placeholder": "you@example.com",
        "field_type": "email",
        "is_required": True,
    },
    {
        "key": "phone",
        "label": "Phone Number (optional)",
        "placeholder": "+255 700 000 000",
        "field_type": "tel",
        "is_required": False,
    },
    {
        "key": "subject",
        "label": "Subject",
        "placeholder": "I have a question about...",
        "field_type": "text",
        "is_required": True,
    },
    {
        "key": "message",
        "label": "Message",
        "placeholder": "Write your message here...",
        "field_type": "textarea",
        "is_required": True,
    },
]

AUTOCOMPLETE = {"name": "name", "email": "email", "phone": "tel"}


def _contact_field(row):
    attrs = {"class": TEXTAREA_CLASSES if row["field_type"] == "textarea" else INPUT_CLASSES}
    if row.get("placeholder"):
        attrs["placeholder"] = row["placeholder"]
    if row["key"] in AUTOCOMPLETE:
        attrs["autocomplete"] = AUTOCOMPLETE[row["key"]]
    if row["field_type"] == "number":
        attrs["inputmode"] = "numeric"
    if row["field_type"] == "tel":
        attrs["inputmode"] = "tel"
    if row["field_type"] == "textarea":
        attrs["rows"] = 5

    widgets = {
        "text": forms.TextInput,
        "email": forms.EmailInput,
        "tel": forms.TextInput,
        "number": forms.NumberInput,
        "textarea": forms.Textarea,
    }
    field_class = forms.EmailField if row["field_type"] == "email" else forms.CharField
    return field_class(
        label=row["label"],
        required=bool(row.get("is_required")),
        widget=widgets.get(row["field_type"], forms.TextInput)(attrs=attrs),
    )


class ContactForm(forms.Form):
    """Contact form whose fields are configured by staff in the portal."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        rows = list(
            ContactFormField.objects.filter(is_active=True).values(
                "key", "label", "placeholder", "field_type", "is_required"
            )
        )
        if not rows:
            rows = DEFAULT_CONTACT_FIELDS
        for row in rows:
            if row["key"] in self.fields:
                continue
            self.fields[row["key"]] = _contact_field(row)

    def save(self):
        data = self.cleaned_data
        core = {key: data.get(key, "") for key in CONTACT_CORE_KEYS}
        extra = {
            key: value
            for key, value in data.items()
            if key not in CONTACT_CORE_KEYS
        }
        return ContactMessage.objects.create(extra=extra, **core)


class PartnershipInquiryForm(forms.ModelForm):
    class Meta:
        model = PartnershipInquiry
        fields = [
            "full_name",
            "organization_name",
            "email",
            "phone",
            "partnership_type",
            "proposal",
        ]
        labels = {
            "full_name": "Full Name",
            "organization_name": "Organization Name",
            "email": "Email",
            "phone": "Phone",
            "partnership_type": "Type of Partnership",
            "proposal": "Tell Us About Your Proposal",
        }
        widgets = {
            "full_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "Your full name", "autocomplete": "name"}
            ),
            "organization_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "Your organization"}
            ),
            "email": forms.EmailInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "you@example.com", "autocomplete": "email"}
            ),
            "phone": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "+255 700 000 000", "autocomplete": "tel"}
            ),
            "partnership_type": forms.Select(attrs={"class": INPUT_CLASSES}),
            "proposal": forms.Textarea(
                attrs={"class": TEXTAREA_CLASSES, "rows": 6, "placeholder": "Tell us about your idea and how you would like to work with HOCET."}
            ),
        }

    def clean_proposal(self):
        value = self.cleaned_data["proposal"].strip()
        if len(value) < 20:
            raise forms.ValidationError("Please give us a little more detail (at least 20 characters).")
        return value


class VolunteerApplicationForm(forms.ModelForm):
    class Meta:
        model = VolunteerApplication
        fields = [
            "full_name",
            "email",
            "phone",
            "area_of_interest",
            "skills_experience",
            "motivation",
        ]
        labels = {
            "full_name": "Full Name",
            "email": "Email",
            "phone": "Phone",
            "area_of_interest": "Area of Interest",
            "skills_experience": "Skills / Experience",
            "motivation": "Why Would You Like to Volunteer?",
        }
        widgets = {
            "full_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "Your full name", "autocomplete": "name"}
            ),
            "email": forms.EmailInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "you@example.com", "autocomplete": "email"}
            ),
            "phone": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "+255 700 000 000", "autocomplete": "tel"}
            ),
            "area_of_interest": forms.Select(attrs={"class": INPUT_CLASSES}),
            "skills_experience": forms.Textarea(
                attrs={"class": TEXTAREA_CLASSES, "rows": 4, "placeholder": "Tell us about your skills and experience."}
            ),
            "motivation": forms.Textarea(
                attrs={"class": TEXTAREA_CLASSES, "rows": 5, "placeholder": "Why would you like to volunteer with HOCET?"}
            ),
        }

    def clean_motivation(self):
        value = self.cleaned_data["motivation"].strip()
        if len(value) < 20:
            raise forms.ValidationError("Please tell us a little more (at least 20 characters).")
        return value
