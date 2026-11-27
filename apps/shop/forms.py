from django import forms

from apps.core.content import t
from apps.core.forms import INPUT_CLASSES

from .models import Order


class OrderForm(forms.ModelForm):
    full_name = forms.CharField(
        label=t("Jina Kamili", "Full Name"),
        max_length=160,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Andika jina lako kamili", "Enter your full name"),
            }
        ),
    )
    phone = forms.CharField(
        label=t("Namba ya Simu", "Phone Number"),
        max_length=40,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "+255 700 000 000",
            }
        ),
    )
    address = forms.CharField(
        label=t("Anwani ya Usafirishaji", "Delivery Address"),
        widget=forms.Textarea(
            attrs={
                "class": INPUT_CLASSES + " min-h-24 resize-y",
                "rows": 3,
                "placeholder": t(
                    "Mkoa, Wilaya, Mtaa, na alama maalum",
                    "Region, District, Street, and a nearby landmark",
                ),
            }
        ),
    )
    preferred_date = forms.DateField(
        label=t("Tarehe Unayotaka Kupokea", "Preferred Delivery Date"),
        widget=forms.DateInput(attrs={"class": INPUT_CLASSES, "type": "date"}),
    )
    payment_method = forms.ChoiceField(
        label=t("Njia ya Malipo", "Payment Method"),
        choices=Order.PaymentMethod.choices,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Order
        fields = [
            "full_name",
            "phone",
            "address",
            "preferred_date",
            "payment_method",
        ]
