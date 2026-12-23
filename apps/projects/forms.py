from django import forms

from apps.core.content import t
from apps.core.forms import INPUT_CLASSES

from .models import DonationPledge

AMOUNT_CLASSES = INPUT_CLASSES + " pl-16 text-base font-semibold tabular-nums"
SELECT_CLASSES = INPUT_CLASSES + " appearance-none pr-10"


class DonationPledgeForm(forms.ModelForm):
    name = forms.CharField(
        label=t("Jina Kamili", "Full Name"),
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Jina lako", "Your name"),
                "autocomplete": "name",
            }
        ),
    )
    email = forms.EmailField(
        label=t("Barua Pepe", "Email"),
        widget=forms.EmailInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("barua.pepe@mfano.com", "you@example.com"),
                "autocomplete": "email",
            }
        ),
    )
    phone = forms.CharField(
        label=t("Namba ya Simu", "Phone Number"),
        max_length=40,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("+255 700 000 000", "+255 700 000 000"),
                "autocomplete": "tel",
            }
        ),
    )
    amount = forms.IntegerField(
        label=t("Kiasi (TZS)", "Amount (TZS)"),
        min_value=1000,
        initial=20000,
        widget=forms.NumberInput(
            attrs={
                "class": AMOUNT_CLASSES,
                "min": 1000,
                "step": 1000,
                "x-model": "amount",
                "inputmode": "numeric",
            }
        ),
    )
    payment_method = forms.ChoiceField(
        label=t("Njia ya Malipo", "Payment Method"),
        choices=[
            (DonationPledge.PaymentMethod.MOBILE_MONEY, t("Mobile Money", "Mobile Money")),
            (DonationPledge.PaymentMethod.CARD, t("Kadi", "Card")),
        ],
        initial=DonationPledge.PaymentMethod.MOBILE_MONEY,
        widget=forms.RadioSelect(),
    )
    mobile_network = forms.ChoiceField(
        label=t("Mtandao wa Malipo", "Payment Network"),
        required=False,
        choices=[
            ("", t("Chagua mtandao", "Choose a network")),
            (DonationPledge.MobileNetwork.MPESA, "M-Pesa"),
            (DonationPledge.MobileNetwork.TIGO, "Tigo Pesa"),
            (DonationPledge.MobileNetwork.AIRTEL, "Airtel Money"),
            (DonationPledge.MobileNetwork.HALOPESA, "Halopesa"),
        ],
        widget=forms.Select(
            attrs={
                "class": SELECT_CLASSES,
                "x-model": "mobileNetwork",
                "x-bind:required": "paymentMethod === 'mobile_money'",
            }
        ),
    )
    payment_reference = forms.CharField(
        label=t("Namba ya uthibitisho (si lazima)", "Transaction reference (optional)"),
        required=False,
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": t("Mfano: MPESA123456", "For example: MPESA123456"),
            }
        ),
    )
    is_recurring = forms.BooleanField(
        label=t("Nataka kuchangia kila mwezi", "I want to give every month"),
        required=False,
        widget=forms.CheckboxInput(
            attrs={
                "class": "peer sr-only",
                "x-model": "isRecurring",
            }
        ),
    )
    recurring_interval = forms.ChoiceField(
        label=t("Mzunguko wa mchango", "Giving frequency"),
        required=False,
        choices=[
            (DonationPledge.RecurringInterval.MONTHLY, "Monthly (Kila mwezi)"),
            (DonationPledge.RecurringInterval.WEEKLY, "Weekly (Kila wiki)"),
            (DonationPledge.RecurringInterval.QUARTERLY, "Quarterly (Kila baada ya miezi 3)"),
            (DonationPledge.RecurringInterval.BIANNUAL, "Bi-annually (Kila baada ya miezi 6)"),
            (DonationPledge.RecurringInterval.YEARLY, "Annually (Kila mwaka)"),
        ],
        initial=DonationPledge.RecurringInterval.MONTHLY,
        widget=forms.Select(
            attrs={
                "class": SELECT_CLASSES,
                "x-model": "recurringInterval",
                "x-bind:required": "isRecurring",
            }
        ),
    )

    class Meta:
        model = DonationPledge
        fields = [
            "name",
            "email",
            "phone",
            "amount",
            "payment_method",
            "mobile_network",
            "payment_reference",
            "is_recurring",
            "recurring_interval",
        ]

    def clean(self):
        cleaned_data = super().clean()
        payment_method = cleaned_data.get("payment_method")
        mobile_network = cleaned_data.get("mobile_network")
        is_recurring = cleaned_data.get("is_recurring")
        recurring_interval = cleaned_data.get("recurring_interval")

        if payment_method == DonationPledge.PaymentMethod.MOBILE_MONEY and not mobile_network:
            self.add_error(
                "mobile_network",
                t("Chagua mtandao wa malipo.", "Choose a payment network."),
            )
        elif payment_method != DonationPledge.PaymentMethod.MOBILE_MONEY:
            cleaned_data["mobile_network"] = ""

        if is_recurring and not recurring_interval:
            self.add_error(
                "recurring_interval",
                t("Chagua mzunguko wa mchango.", "Choose a giving frequency."),
            )
        elif not is_recurring:
            cleaned_data["recurring_interval"] = ""

        return cleaned_data
