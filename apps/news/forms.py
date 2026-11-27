from django import forms

from apps.core.content import t
from apps.core.forms import INPUT_CLASSES, TEXTAREA_CLASSES

from .models import Post


class PostForm(forms.ModelForm):
    title = forms.CharField(
        label=t("Kichwa cha Habari", "News Title"),
        max_length=200,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Andika kichwa cha habari", "Enter the news title"),
            }
        ),
    )
    slug = forms.SlugField(
        label=t("Kiungo (Slug)", "Slug"),
        max_length=220,
        help_text=t(
            "Tumia herufi ndogo, namba na viunganishi pekee.",
            "Use lowercase letters, numbers and hyphens only.",
        ),
        widget=forms.TextInput(attrs={"class": INPUT_CLASSES}),
    )
    content = forms.CharField(
        label=t("Maudhui ya Habari", "News Content"),
        widget=forms.Textarea(
            attrs={
                "class": TEXTAREA_CLASSES,
                "rows": 10,
                "placeholder": t("Andika maudhui hapa...", "Write the content here..."),
            }
        ),
    )
    image = forms.ImageField(
        label=t("Picha ya Habari", "News Image"),
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": INPUT_CLASSES}),
    )
    is_published = forms.BooleanField(
        label=t("Chapisha habari hii", "Publish this news"),
        required=False,
        widget=forms.CheckboxInput(
            attrs={
                "class": "h-4 w-4 rounded border-slate-300 text-hocet focus:ring-hocet",
            }
        ),
    )

    class Meta:
        model = Post
        fields = ["title", "slug", "content", "image", "is_published"]
