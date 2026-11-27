from django import forms

from apps.core.content import t
from apps.core.forms import INPUT_CLASSES, TEXTAREA_CLASSES

from .models import StaffMember


class StaffMemberForm(forms.ModelForm):
    full_name = forms.CharField(
        label=t("Jina Kamili", "Full Name"),
        max_length=160,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Andika jina kamili", "Enter the full name"),
            }
        ),
    )
    role = forms.CharField(
        label=t("Cheo", "Role"),
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Mfano: Mkurugenzi, Mwalimu", "Example: Director, Teacher"),
            }
        ),
    )
    group = forms.ChoiceField(
        label=t("Kundi", "Group"),
        choices=StaffMember.Group.choices,
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )
    photo = forms.ImageField(
        label=t("Picha ya Staff", "Staff Photo"),
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": INPUT_CLASSES}),
    )
    bio = forms.CharField(
        label=t("Maelezo Mafupi", "Short Bio"),
        widget=forms.Textarea(
            attrs={
                "class": TEXTAREA_CLASSES,
                "rows": 4,
                "placeholder": t("Andika maelezo mafupi...", "Write a short bio..."),
            }
        ),
    )
    phone = forms.CharField(
        label=t("Namba ya Simu", "Phone Number"),
        required=False,
        max_length=40,
        widget=forms.TextInput(attrs={"class": INPUT_CLASSES, "placeholder": "+255 700 000 000"}),
    )
    email = forms.EmailField(
        label=t("Barua Pepe", "Email"),
        required=False,
        widget=forms.EmailInput(attrs={"class": INPUT_CLASSES, "placeholder": "name@hocet.ac.tz"}),
    )
    facebook = forms.URLField(
        label="Facebook",
        required=False,
        widget=forms.URLInput(attrs={"class": INPUT_CLASSES, "placeholder": "https://facebook.com/..."}),
    )
    linkedin = forms.URLField(
        label="LinkedIn",
        required=False,
        widget=forms.URLInput(attrs={"class": INPUT_CLASSES, "placeholder": "https://linkedin.com/in/..."}),
    )
    twitter = forms.URLField(
        label="Twitter",
        required=False,
        widget=forms.URLInput(attrs={"class": INPUT_CLASSES, "placeholder": "https://twitter.com/..."}),
    )
    is_active = forms.BooleanField(
        label=t("Yupo kazini kwa sasa", "Currently active"),
        required=False,
        widget=forms.CheckboxInput(
            attrs={"class": "h-4 w-4 rounded border-slate-300 text-hocet focus:ring-hocet"}
        ),
    )
    order = forms.IntegerField(
        label=t("Kipaumbele cha kuonyeshwa", "Display order"),
        required=False,
        widget=forms.NumberInput(attrs={"class": INPUT_CLASSES}),
    )

    class Meta:
        model = StaffMember
        fields = [
            "full_name",
            "role",
            "group",
            "photo",
            "bio",
            "phone",
            "email",
            "facebook",
            "linkedin",
            "twitter",
            "is_active",
            "order",
        ]
