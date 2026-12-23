import re

from django import forms
from django.utils import timezone

from apps.children.models import Child
from apps.core.content import t
from apps.core.forms import INPUT_CLASSES

from . import azampay
from .models import FullSponsorshipRequest, Order, RecurringDonation, Sponsorship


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
    email = forms.EmailField(
        label=t("Barua Pepe (hiari)", "Email (optional)"),
        required=False,
        widget=forms.EmailInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "you@example.com",
            }
        ),
    )
    phone = forms.CharField(
        label=t("Namba ya Simu", "Phone Number"),
        max_length=40,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "+255 712 345 678",
                "inputmode": "tel",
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
        initial=Order.PaymentMethod.MOBILE_MONEY,
        widget=forms.RadioSelect,
    )

    def clean(self):
        cleaned = super().clean()
        phone = cleaned.get("phone")
        method = cleaned.get("payment_method")
        if phone and method == Order.PaymentMethod.MOBILE_MONEY and not azampay.provider_for_phone(phone):
            self.add_error(
                "phone",
                t(
                    "Hatukuweza kutambua mtandao wa simu kutoka namba hii. Tumia namba halali ya Airtel, M-Pesa, Tigo, HaloPesa au TTCL.",
                    "We could not detect your mobile network from this number. Use a valid Airtel, M-Pesa, Tigo, HaloPesa or TTCL number.",
                ),
            )
        return cleaned

    class Meta:
        model = Order
        fields = [
            "full_name",
            "email",
            "phone",
            "address",
            "preferred_date",
            "payment_method",
        ]


def luhn_is_valid(number):
    """Luhn checksum used to catch mistyped card numbers."""
    digits = [int(char) for char in str(number) if char.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum = 0
    for index, digit in enumerate(reversed(digits)):
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def detect_card_brand(digits):
    if not digits:
        return ""
    if digits.startswith("4"):
        return "Visa"
    if digits[:2] in {"51", "52", "53", "54", "55"}:
        return "MasterCard"
    if digits[:4].isdigit() and 2221 <= int(digits[:4]) <= 2720:
        return "MasterCard"
    return ""


class CardDetailsForm(forms.Form):
    card_number = forms.CharField(
        label=t("Namba ya Kadi", "Card Number"),
        max_length=23,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "1234 5678 9012 3456",
                "autocomplete": "cc-number",
                "inputmode": "numeric",
                "data-card-number": "",
            }
        ),
    )
    expiry = forms.CharField(
        label=t("Tarehe ya Kuisha", "Expiry Date"),
        max_length=5,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "MM/YY",
                "autocomplete": "cc-exp",
                "inputmode": "numeric",
                "data-card-expiry": "",
            }
        ),
    )
    cvv = forms.CharField(
        label=t("Security Code (CVV)", "Security Code (CVV)"),
        max_length=4,
        widget=forms.PasswordInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "CVV",
                "autocomplete": "cc-csc",
                "inputmode": "numeric",
                "data-card-cvv": "",
            }
        ),
    )
    card_holder_name = forms.CharField(
        label=t("Jina la Mmiliki wa Kadi", "Cardholder Name"),
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Jina kama lilivyo kwenye kadi", "Name as printed on the card"),
                "autocomplete": "cc-name",
            }
        ),
    )

    def clean_card_number(self):
        raw = self.cleaned_data.get("card_number", "")
        digits = "".join(char for char in raw if char.isdigit())
        if not luhn_is_valid(digits):
            raise forms.ValidationError(
                t("Weka namba sahihi ya kadi.", "Enter a valid card number.")
            )
        brand = detect_card_brand(digits)
        if brand not in ("Visa", "MasterCard"):
            raise forms.ValidationError(
                t("Tunakubali Visa au MasterCard pekee.", "Only Visa or MasterCard are accepted.")
            )
        self.card_digits = digits
        return digits

    def clean_expiry(self):
        value = (self.cleaned_data.get("expiry") or "").strip()
        match = re.match(r"^(\d{1,2})\s*/\s*(\d{2})$", value)
        if not match:
            raise forms.ValidationError(
                t("Tumia muundo wa MM/YY.", "Use the MM/YY format.")
            )
        month = int(match.group(1))
        year = 2000 + int(match.group(2))
        if not 1 <= month <= 12:
            raise forms.ValidationError(t("Mwezi si sahihi.", "Enter a valid month."))
        today = timezone.localdate()
        if (year, month) < (today.year, today.month):
            raise forms.ValidationError(
                t("Kadi hii imeisha muda wake.", "This card has expired.")
            )
        self.expiry_month = month
        self.expiry_year = year
        return value

    def clean_cvv(self):
        value = (self.cleaned_data.get("cvv") or "").strip()
        if not value.isdigit() or len(value) not in (3, 4):
            raise forms.ValidationError(
                t("CVV si sahihi.", "Enter a valid security code.")
            )
        return value

    def clean(self):
        cleaned = super().clean()
        digits = getattr(self, "card_digits", "")
        if digits:
            self.last4 = digits[-4:]
            self.brand = detect_card_brand(digits)
        return cleaned


class RecurringDonationForm(forms.ModelForm):
    amount = forms.IntegerField(
        label="Monthly amount (TZS)",
        min_value=1000,
        initial=10000,
        widget=forms.NumberInput(
            attrs={
                "class": INPUT_CLASSES,
                "min": 1000,
                "step": 1000,
                "inputmode": "numeric",
                "data-recurring-amount": "",
            }
        ),
    )
    duration_months = forms.TypedChoiceField(
        label="Duration",
        required=False,
        choices=[
            ("", "Ongoing (every month)"),
            (3, "3 months"),
            (6, "6 months"),
            (12, "12 months"),
        ],
        coerce=int,
        empty_value=None,
        initial="",
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )
    payment_method = forms.ChoiceField(
        label="Payment method",
        choices=[
            (Order.PaymentMethod.MOBILE_MONEY, "Mobile Money"),
            (Order.PaymentMethod.CARD, "Card (Visa/MasterCard)"),
        ],
        initial=Order.PaymentMethod.MOBILE_MONEY,
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )
    child = forms.ModelChoiceField(
        label="Child to sponsor",
        queryset=Child.objects.filter(is_active=True),
        required=False,
        empty_label="Choose a child (optional)",
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )

    class Meta:
        model = RecurringDonation
        fields = [
            "donor_name",
            "donor_email",
            "donor_phone",
            "donor_address",
            "amount",
            "donation_type",
            "child",
            "duration_months",
            "payment_method",
        ]
        widgets = {
            "donor_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "Your full name"}
            ),
            "donor_email": forms.EmailInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "you@example.com"}
            ),
            "donor_phone": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "+255 712 345 678"}
            ),
            "donor_address": forms.Textarea(
                attrs={
                    "class": INPUT_CLASSES,
                    "rows": 2,
                    "placeholder": "Your address (optional)",
                }
            ),
            "donation_type": forms.Select(attrs={"class": INPUT_CLASSES}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["donation_type"].required = False
        self.fields["donation_type"].initial = RecurringDonation.DonationType.INSTITUTION

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get("donation_type"):
            cleaned_data["donation_type"] = RecurringDonation.DonationType.INSTITUTION
        if (
            cleaned_data.get("donation_type") == RecurringDonation.DonationType.CHILD
            and not cleaned_data.get("child")
        ):
            self.add_error(
                "child", "Choose the child you want to sponsor for a monthly child donation."
            )
        return cleaned_data

    def clean(self):
        cleaned = super().clean()
        phone = cleaned.get("donor_phone")
        method = cleaned.get("payment_method")
        if (
            phone
            and method == Order.PaymentMethod.MOBILE_MONEY
            and not azampay.provider_for_phone(phone)
        ):
            self.add_error(
                "donor_phone",
                "We could not detect your mobile network from this number. "
                "Use a valid Airtel, M-Pesa, Tigo, HaloPesa or TTCL number.",
            )
        return cleaned


class SponsorshipForm(forms.Form):
    child_slug = forms.ChoiceField(label="Child", choices=())
    sponsor_name = forms.CharField(
        label="Your full name",
        max_length=120,
        widget=forms.TextInput(attrs={"class": INPUT_CLASSES, "placeholder": "Your full name"}),
    )
    sponsor_email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={"class": INPUT_CLASSES, "placeholder": "you@example.com"}),
    )
    sponsor_phone = forms.CharField(
        label="Phone number",
        max_length=40,
        widget=forms.TextInput(attrs={"class": INPUT_CLASSES, "placeholder": "+255 712 345 678"}),
    )
    sponsor_address = forms.CharField(
        label="Address",
        required=False,
        widget=forms.Textarea(
            attrs={"class": INPUT_CLASSES + " min-h-20 resize-y", "rows": 2, "placeholder": "Region, District, Street"}
        ),
    )
    sponsor_relationship = forms.ChoiceField(
        label="Your relationship to the child",
        choices=Sponsorship.Relationship.choices,
        initial=Sponsorship.Relationship.SPONSOR,
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )
    sponsorship_type = forms.ChoiceField(
        label="Sponsorship type",
        choices=Sponsorship.SponsorshipType.choices,
        initial=Sponsorship.SponsorshipType.FULL,
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )
    duration = forms.ChoiceField(
        label="Duration",
        choices=Sponsorship.Duration.choices,
        initial=Sponsorship.Duration.FORM_FOUR,
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )
    duration_years = forms.IntegerField(
        label="Number of years (if other)",
        required=False,
        min_value=1,
        max_value=15,
        widget=forms.NumberInput(attrs={"class": INPUT_CLASSES, "min": 1, "max": 15, "placeholder": "e.g. 5"}),
    )
    amount_per_month = forms.IntegerField(
        label="Amount per month (TZS)",
        min_value=1000,
        initial=50000,
        widget=forms.NumberInput(attrs={"class": INPUT_CLASSES, "min": 1000, "step": 1000, "inputmode": "numeric"}),
    )
    payment_method = forms.ChoiceField(
        label="Payment method",
        choices=[
            (Order.PaymentMethod.MOBILE_MONEY, "Mobile Money"),
            (Order.PaymentMethod.CARD, "Card (Visa/MasterCard)"),
        ],
        initial=Order.PaymentMethod.MOBILE_MONEY,
        widget=forms.Select(attrs={"class": INPUT_CLASSES}),
    )

    def __init__(self, *args, child_options=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["child_slug"].choices = list(child_options)

    def clean(self):
        cleaned = super().clean()
        duration = cleaned.get("duration")
        if duration == Sponsorship.Duration.OTHER and not cleaned.get("duration_years"):
            self.add_error("duration_years", "Enter the number of years.")
        phone = cleaned.get("sponsor_phone")
        method = cleaned.get("payment_method")
        if (
            phone
            and method == Order.PaymentMethod.MOBILE_MONEY
            and not azampay.provider_for_phone(phone)
        ):
            self.add_error(
                "sponsor_phone",
                "We could not detect your mobile network from this number. "
                "Use a valid Airtel, M-Pesa, Tigo, HaloPesa or TTCL number.",
            )
        return cleaned


class FullSponsorshipForm(forms.ModelForm):
    amount_per_month = forms.IntegerField(
        label="Monthly amount (TZS)",
        min_value=10000,
        initial=50000,
        widget=forms.NumberInput(
            attrs={"class": INPUT_CLASSES, "min": 10000, "step": 5000, "inputmode": "numeric"}
        ),
    )

    class Meta:
        model = FullSponsorshipRequest
        fields = [
            "sponsor_name",
            "sponsor_email",
            "sponsor_phone",
            "sponsor_address",
            "guardian_relationship",
            "duration",
            "amount_per_month",
            "payment_method",
        ]
        widgets = {
            "sponsor_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "Your full name"}
            ),
            "sponsor_email": forms.EmailInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "you@example.com"}
            ),
            "sponsor_phone": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "placeholder": "+255 712 345 678"}
            ),
            "sponsor_address": forms.Textarea(
                attrs={"class": INPUT_CLASSES, "rows": 2, "placeholder": "Your address"}
            ),
            "guardian_relationship": forms.Select(attrs={"class": INPUT_CLASSES}),
            "duration": forms.Select(attrs={"class": INPUT_CLASSES}),
            "payment_method": forms.Select(attrs={"class": INPUT_CLASSES}),
        }
