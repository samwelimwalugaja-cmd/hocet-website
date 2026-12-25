import calendar

from django.conf import settings
from django.db import IntegrityError, models, transaction
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import SoftDeleteModel


DEFAULT_UNIT_PRICES = {
    "farm": {"kilo": 1500},
    "livestock": {"piece": 25000},
    "merchandise": {"piece": 10000},
}

UNIT_RULES = (
    (("mayai", "egg"), ("tray",)),
    (
        ("nyanya", "tomato", "biringanya", "eggplant", "spinachi", "spinach", "pilipili"),
        ("kilo", "pack"),
    ),
    (("nguruwe", "pig", "ng'ombe", "cow", "cattle", "beef"), ("piece",)),
)

CATEGORY_UNITS = {
    "farm": ("kilo", "pack"),
    "livestock": ("piece",),
    "merchandise": ("piece",),
}


def suggested_units(title, category=""):
    """Pick sensible units for a product based on its name and category."""
    name = (title or "").lower()
    for keywords, units in UNIT_RULES:
        if any(keyword in name for keyword in keywords):
            return list(units)
    return list(CATEGORY_UNITS.get(category, ("piece",)))


class ShopCategory(SoftDeleteModel):
    """A staff-managed category shown on the HOCET Shop home page."""

    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=90, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=60,
        blank=True,
        default="",
        help_text="Optional Phosphor icon, for example ph-egg.",
    )
    image = models.ImageField(upload_to="shop/categories/", blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "shop category"
        verbose_name_plural = "shop categories"

    def __str__(self):
        return self.name

    @property
    def icon_class(self):
        icon = (self.icon or "").strip()
        if not icon:
            return ""
        return icon if icon.startswith("ph ") else f"ph {icon}"

    @property
    def image_url(self):
        if not self.image:
            return ""
        name = str(self.image)
        if name.startswith(("http://", "https://", "/")):
            return name
        return self.image.url

    @property
    def product_count(self):
        return self.products.filter(is_active=True).count()


class Product(SoftDeleteModel):
    class Category(models.TextChoices):
        FARM = "farm", "Farm Products"
        LIVESTOCK = "livestock", "Livestock"
        MERCHANDISE = "merchandise", "Merchandise"

    class Unit(models.TextChoices):
        TRAY = "tray", "Tray"
        KILO = "kilo", "Kg"
        PACK = "pack", "Pack (Kifurushi)"
        PIECE = "piece", "Piece"

    title = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160, blank=True)
    slug = models.SlugField(max_length=180, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    shop_category = models.ForeignKey(
        ShopCategory,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="products",
    )
    summary = models.TextField()
    summary_en = models.TextField(blank=True)
    description = models.TextField()
    description_en = models.TextField(blank=True)
    impact = models.TextField()
    impact_en = models.TextField(blank=True)
    image = models.ImageField(upload_to="shop/", blank=True, default="img/shop/all.jpg")
    allowed_units = models.JSONField(default=list, blank=True)
    unit_type = models.CharField(
        max_length=10,
        choices=Unit.choices,
        blank=True,
        default="",
        help_text="The main unit used for this product.",
    )
    unit_prices = models.JSONField(default=dict, blank=True)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "product"
        verbose_name_plural = "products"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("shop:product_detail", kwargs={"pk": self.pk})

    @property
    def display_title(self):
        return self.title_en or self.title

    @property
    def display_summary(self):
        return self.summary_en or self.summary

    @property
    def display_description(self):
        return self.description_en or self.description

    @property
    def display_impact(self):
        return self.impact_en or self.impact

    @property
    def image_url(self):
        name = str(self.image)
        if not name:
            return ""
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            url = static(name)
            return url if url.startswith("/") else f"/{url}"
        return self.image.url

    def save(self, *args, **kwargs):
        if not self.allowed_units:
            self.allowed_units = suggested_units(self.title, self.category)
        if self.unit_type:
            units = [value for value in self.allowed_units if value != self.unit_type]
            self.allowed_units = [self.unit_type, *units]
        elif self.allowed_units:
            self.unit_type = self.allowed_units[0]
        super().save(*args, **kwargs)

    @property
    def allowed_unit_values(self):
        valid = set(dict(self.Unit.choices))
        units = [value for value in (self.allowed_units or []) if value in valid]
        return units or suggested_units(self.title, self.category)

    @property
    def effective_unit_prices(self):
        prices = self.unit_prices or DEFAULT_UNIT_PRICES.get(self.category, {})
        allowed = set(self.allowed_unit_values)
        return {
            value: int(price)
            for value, price in prices.items()
            if value in allowed and price is not None
        }

    @property
    def unit_options(self):
        prices = self.effective_unit_prices
        allowed = self.allowed_unit_values
        fallback = next((prices[unit] for unit in allowed if unit in prices), 0)
        if not fallback and prices:
            fallback = next(iter(prices.values()))
        options = []
        labels = dict(self.Unit.choices)
        for value in allowed:
            price = prices.get(value, fallback)
            options.append(
                {
                    "value": value,
                    "label": labels[value],
                    "price": price,
                    "price_label": f"{price:,}",
                }
            )
        return options

    @property
    def unit_choices(self):
        return [(option["value"], option["label"]) for option in self.unit_options]

    @property
    def default_unit(self):
        options = self.unit_options
        values = [option["value"] for option in options]
        if self.unit_type in values:
            return self.unit_type
        return values[0] if values else ""

    @property
    def unit_type_label(self):
        return dict(self.Unit.choices).get(self.unit_type, "")

    def price_for(self, unit):
        return self.effective_unit_prices.get(unit, 0)


PRODUCT_CODE_RULES = (
    (("mayai", "egg"), "EGG"),
    (("nyanya", "tomato"), "TOMATO"),
    (("nguruwe", "pig"), "PIG"),
    (("ng'ombe", "ngombe", "cow", "cattle", "beef"), "COW"),
    (("mbuzi", "goat"), "GOAT"),
    (("biringanya", "eggplant"), "EGGPLANT"),
    (("spinachi", "spinach"), "SPINACH"),
    (("mahindi", "maize"), "MAIZE"),
    (("viazi", "potato"), "POTATO"),
    (("kuku", "chicken"), "CHICKEN"),
    (("mchele", "rice"), "RICE"),
    (("ndizi", "banana"), "BANANA"),
)


def product_code(product):
    """A short uppercase code for a product, e.g. EGG, TOMATO, PIG."""
    if product is None:
        return "ITEM"
    haystack = f"{product.slug or ''} {product.title or ''}".lower()
    for keywords, code in PRODUCT_CODE_RULES:
        if any(keyword in haystack for keyword in keywords):
            return code
    base = slugify(product.title or product.slug or "item").upper().replace("-", "")
    return base[:14] or "ITEM"


def generate_order_number(order):
    """Build HOCET-<PRODUCT>-<YEAR>-<SEQUENCE> (sequence per product and year)."""
    code = product_code(order.product)
    year = timezone.localdate().year
    prefix = f"HOCET-{code}-{year}-"
    last = (
        Order.all_objects.filter(order_number__startswith=prefix)
        .order_by("-pk")
        .values_list("order_number", flat=True)
        .first()
    )
    sequence = 1
    if last:
        tail = last.rsplit("-", 1)[-1]
        if tail.isdigit():
            sequence = int(tail) + 1
    return f"{prefix}{sequence:04d}"


class Order(SoftDeleteModel):
    class PaymentMethod(models.TextChoices):
        MOBILE_MONEY = "mobile_money", "Mobile Money (AzamPay)"
        CARD = "card", "Card (Visa/MasterCard)"
        MANUAL = "manual", "Manual Payment"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PENDING_CONFIRMATION = "pending_confirmation", "Pending confirmation"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    class FulfillmentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        DELIVERED = "delivered", "Delivered"

    class DeliveryStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY_FOR_PICKUP = "ready_for_pickup", "Ready for Pickup"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="orders", null=True, blank=True
    )
    full_name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40)
    address = models.TextField(null=True, blank=True)
    preferred_date = models.DateField(null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_type = models.CharField(
        max_length=10, choices=Product.Unit.choices, default=Product.Unit.KILO
    )
    unit_price = models.PositiveIntegerField(default=0)
    total_price = models.PositiveIntegerField(default=0)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    order_number = models.CharField(max_length=32, unique=True, blank=True, editable=False)
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True,
    )
    azampay_transaction_id = models.CharField(max_length=120, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    fulfillment_status = models.CharField(
        max_length=12,
        choices=FulfillmentStatus.choices,
        default=FulfillmentStatus.PENDING,
        db_index=True,
    )
    delivery_status = models.CharField(
        max_length=20,
        choices=DeliveryStatus.choices,
        default=DeliveryStatus.PENDING,
        db_index=True,
    )
    delivery_notes = models.TextField(blank=True, default="")
    expected_delivery_date = models.DateField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    tracking_number = models.CharField(max_length=120, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    is_fulfilled = models.BooleanField(default=False)
    notified_at = models.DateTimeField(null=True, blank=True)
    sms_sent = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "order"
        verbose_name_plural = "orders"

    def __str__(self):
        item = self.product.title if self.product_id else "Manual Payment"
        return f"{self.order_number or self.pk} - {self.full_name} - {item}"

    def save(self, *args, **kwargs):
        if self._state.adding and not self.order_number:
            attempts = 0
            while True:
                self.order_number = generate_order_number(self)
                try:
                    with transaction.atomic():
                        super().save(*args, **kwargs)
                    break
                except IntegrityError:
                    attempts += 1
                    self.order_number = ""
                    if attempts >= 5:
                        raise
        else:
            super().save(*args, **kwargs)

        updates = {}
        if self.fulfillment_status == self.FulfillmentStatus.DELIVERED and not self.is_fulfilled:
            self.is_fulfilled = True
            type(self).all_objects.filter(pk=self.pk).update(is_fulfilled=True)

    @property
    def is_paid(self):
        return self.payment_status == self.PaymentStatus.PAID

    @property
    def is_card_payment(self):
        return self.payment_method == self.PaymentMethod.CARD

    @property
    def is_manual_payment(self):
        return self.payment_method == self.PaymentMethod.MANUAL

    @property
    def is_expired(self):
        return bool(self.expires_at and timezone.now() > self.expires_at)

    @property
    def is_invoice_expired(self):
        return self.is_expired and not self.is_paid

    @property
    def payment_status_label(self):
        return self.get_payment_status_display()

    DELIVERY_RANKS = {
        "pending": 1,
        "processing": 2,
        "ready_for_pickup": 3,
        "shipped": 4,
        "delivered": 5,
        "cancelled": 0,
    }

    @property
    def delivery_rank(self):
        return self.DELIVERY_RANKS.get(self.delivery_status, 0)

    @property
    def delivery_timeline(self):
        steps = [
            ("pending", "Order Placed"),
            ("processing", "Processing"),
            ("ready_for_pickup", "Ready for Pickup"),
            ("shipped", "Shipped"),
            ("delivered", "Delivered"),
        ]
        rank = self.delivery_rank
        return [
            {
                "key": key,
                "label": label,
                "done": rank >= self.DELIVERY_RANKS[key],
                "active": rank == self.DELIVERY_RANKS[key],
            }
            for key, label in steps
        ]

    @property
    def delivery_notes_display(self):
        if self.delivery_notes:
            return self.delivery_notes
        defaults = {
            "processing": "Your order is being prepared.",
            "ready_for_pickup": "Ready for pickup at HOCET Secondary School.",
            "shipped": "Your order has been shipped.",
            "delivered": "Your order has been delivered.",
            "cancelled": "This order has been cancelled. Please contact HOCET for help.",
        }
        return defaults.get(self.delivery_status, "Your order has been received.")

    @property
    def latest_transaction(self):
        return self.transactions.order_by("-created_at").first()

    @property
    def quantity_display(self):
        return f"{self.quantity} {self.get_unit_type_display()}"

    @property
    def unit(self):
        return self.unit_type

    @unit.setter
    def unit(self, value):
        self.unit_type = value

    def get_unit_display(self):
        return self.get_unit_type_display()


class PaymentTransaction(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="transactions")
    external_id = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=20, default="pending")
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    provider = models.CharField(max_length=40, blank=True)
    reference = models.CharField(max_length=120, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "payment transaction"
        verbose_name_plural = "payment transactions"

    def __str__(self):
        return f"{self.external_id} ({self.status})"


class CardPayment(models.Model):
    """A card payment attempt. The full card number is never stored."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="card_payments",
    )
    donation = models.ForeignKey(
        "projects.DonationPledge",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="card_payments",
    )
    last4 = models.CharField(max_length=4, help_text="Only the last 4 digits of the card.")
    card_holder_name = models.CharField(max_length=120)
    expiry_month = models.PositiveSmallIntegerField()
    expiry_year = models.PositiveSmallIntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    transaction_id = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "card payment"
        verbose_name_plural = "card payments"

    def __str__(self):
        return f"{self.card_number} ({self.status})"

    @property
    def card_number(self):
        """Masked number - the full card number is never stored."""
        return f"**** **** **** {self.last4}" if self.last4 else ""

    @property
    def expiry_display(self):
        return f"{self.expiry_month:02d}/{self.expiry_year % 100:02d}"


def _add_months(value, months):
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


def generate_donation_code(year=None):
    year = year or timezone.localdate().year
    prefix = f"HOCET-DON-{year}-"
    last = (
        RecurringDonation.objects.filter(donation_code__startswith=prefix)
        .order_by("-pk")
        .values_list("donation_code", flat=True)
        .first()
    )
    sequence = 1
    if last:
        tail = last.rsplit("-", 1)[-1]
        if tail.isdigit():
            sequence = int(tail) + 1
    return f"{prefix}{sequence:04d}"


class RecurringDonation(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        CANCELLED = "cancelled", "Cancelled"
        EXPIRED = "expired", "Expired"

    class DonationType(models.TextChoices):
        INSTITUTION = "institution", "HOCET Institution"
        CHILD = "child", "Sponsor a Child"

    donor_name = models.CharField(max_length=120)
    donor_email = models.EmailField(blank=True)
    donor_phone = models.CharField(max_length=40)
    donor_address = models.TextField(blank=True, default="")
    donation_type = models.CharField(
        max_length=12, choices=DonationType.choices, default=DonationType.INSTITUTION
    )
    child = models.ForeignKey(
        "children.Child",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="recurring_donations",
    )
    amount = models.PositiveIntegerField(default=0)
    duration_months = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Leave empty for an ongoing monthly donation."
    )
    payment_method = models.CharField(max_length=20, choices=Order.PaymentMethod.choices)
    donation_code = models.CharField(max_length=32, unique=True, blank=True, editable=False)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.ACTIVE, db_index=True
    )
    start_date = models.DateField(default=timezone.localdate)
    next_payment_date = models.DateField(null=True, blank=True)
    last_reminder_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "recurring donation"
        verbose_name_plural = "recurring donations"

    def __str__(self):
        return f"{self.donation_code} - {self.donor_name}"

    def save(self, *args, **kwargs):
        if not self.next_payment_date:
            self.next_payment_date = _add_months(self.start_date, 1)
        if self._state.adding and not self.donation_code:
            attempts = 0
            while True:
                self.donation_code = generate_donation_code()
                try:
                    with transaction.atomic():
                        super().save(*args, **kwargs)
                    break
                except IntegrityError:
                    attempts += 1
                    self.donation_code = ""
                    if attempts >= 5:
                        raise
            return
        super().save(*args, **kwargs)

    @property
    def months_paid(self):
        return self.transactions.filter(status="success").count()

    @property
    def months_remaining(self):
        if self.duration_months is None:
            return None
        return max(0, self.duration_months - self.months_paid)

    @property
    def is_complete(self):
        return self.duration_months is not None and self.months_paid >= self.duration_months

    @property
    def duration_label(self):
        return "Ongoing" if self.duration_months is None else f"{self.duration_months} months"

    @property
    def days_until_payment(self):
        if not self.next_payment_date:
            return None
        return (self.next_payment_date - timezone.localdate()).days

    @property
    def is_reminder_due(self):
        days = self.days_until_payment
        return (
            self.status == self.Status.ACTIVE
            and days is not None
            and 0 <= days <= 5
        )

    @property
    def donation_target(self):
        if self.donation_type == self.DonationType.CHILD and self.child_id:
            return self.child.full_name or self.child.name
        return "HOCET"

    @property
    def donation_type_label(self):
        if self.donation_type == self.DonationType.CHILD and self.child_id:
            return self.child.full_name or self.child.name
        return self.get_donation_type_display()

    @property
    def can_receive_payment(self):
        return self.status in {self.Status.ACTIVE, self.Status.PAUSED}

    def record_payment(self, *, transaction_id="", amount=None, status="success"):
        record = DonationTransaction.objects.create(
            recurring_donation=self,
            amount=amount if amount is not None else self.amount,
            payment_method=self.payment_method,
            transaction_id=transaction_id or "",
            status=status,
        )
        if status == "success":
            self.next_payment_date = _add_months(self.start_date, self.months_paid + 1)
            if self.is_complete:
                self.status = self.Status.EXPIRED
            self.save(update_fields=["next_payment_date", "status"])
        return record

    def extend(self, months=1):
        if self.duration_months is None:
            return False
        self.duration_months += months
        if self.status == self.Status.EXPIRED and (self.months_remaining or 0) > 0:
            self.status = self.Status.ACTIVE
        self.save(update_fields=["duration_months", "status"])
        return True

    def confirm_transaction(self, transaction_record, transaction_id=""):
        transaction_record.status = DonationTransaction.Status.SUCCESS
        if transaction_id:
            transaction_record.transaction_id = transaction_id
        transaction_record.save(update_fields=["status", "transaction_id"])
        self.next_payment_date = _add_months(self.start_date, self.months_paid + 1)
        if self.is_complete:
            self.status = self.Status.EXPIRED
        self.save(update_fields=["next_payment_date", "status"])


class DonationTransaction(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        INITIATED = "initiated", "Initiated"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    recurring_donation = models.ForeignKey(
        RecurringDonation,
        on_delete=models.CASCADE,
        related_name="transactions",
        null=True,
        blank=True,
    )
    sponsorship = models.ForeignKey(
        "Sponsorship",
        on_delete=models.CASCADE,
        related_name="transactions",
        null=True,
        blank=True,
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=20, choices=Order.PaymentMethod.choices)
    transaction_id = models.CharField(max_length=120, blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "donation transaction"
        verbose_name_plural = "donation transactions"

    def __str__(self):
        return f"{self.recurring_donation.donation_code} ({self.status})"


def generate_sponsorship_code(year=None):
    year = year or timezone.localdate().year
    prefix = f"HOCET-SPO-{year}-"
    last = (
        Sponsorship.objects.filter(donation_code__startswith=prefix)
        .order_by("-pk")
        .values_list("donation_code", flat=True)
        .first()
    )
    sequence = 1
    if last:
        tail = last.rsplit("-", 1)[-1]
        if tail.isdigit():
            sequence = int(tail) + 1
    return f"{prefix}{sequence:04d}"


class Sponsorship(models.Model):
    """A full or partial sponsorship of a Child, approved by Head Office."""

    class SponsorshipType(models.TextChoices):
        FULL = "full", "Full Sponsorship"
        PARTIAL = "partial", "Partial Sponsorship"

    class Duration(models.TextChoices):
        FORM_FOUR = "form_four", "Until Form Four"
        FORM_SIX = "form_6", "Until Form Six"
        COLLEGE = "college", "Until College"
        OTHER = "other", "Other years"

    class Status(models.TextChoices):
        PENDING_APPROVAL = "pending_approval", "Pending approval"
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    class Relationship(models.TextChoices):
        PARENT = "parent", "Parent"
        GUARDIAN = "guardian", "Guardian"
        SPONSOR = "sponsor", "Sponsor"

    child = models.ForeignKey(
        "children.Child", on_delete=models.PROTECT, related_name="sponsorships"
    )
    sponsor_name = models.CharField(max_length=120)
    sponsor_email = models.EmailField()
    sponsor_phone = models.CharField(max_length=40)
    sponsor_address = models.TextField(blank=True)
    sponsor_relationship = models.CharField(
        max_length=12, choices=Relationship.choices, default=Relationship.SPONSOR
    )
    sponsorship_type = models.CharField(
        max_length=10, choices=SponsorshipType.choices, default=SponsorshipType.PARTIAL
    )
    duration = models.CharField(
        max_length=12, choices=Duration.choices, default=Duration.FORM_FOUR
    )
    duration_years = models.PositiveSmallIntegerField(null=True, blank=True)
    amount_per_month = models.PositiveIntegerField(default=0)
    payment_method = models.CharField(
        max_length=20,
        choices=Order.PaymentMethod.choices,
        default=Order.PaymentMethod.MOBILE_MONEY,
    )
    donation_code = models.CharField(max_length=32, unique=True, blank=True, editable=False)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING_APPROVAL,
        db_index=True,
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_sponsorships",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "sponsorship"
        verbose_name_plural = "sponsorships"

    def __str__(self):
        return f"{self.donation_code} - {self.sponsor_name} for {self.child}"

    def save(self, *args, **kwargs):
        if self._state.adding and not self.donation_code:
            attempts = 0
            while True:
                self.donation_code = generate_sponsorship_code()
                try:
                    with transaction.atomic():
                        super().save(*args, **kwargs)
                    break
                except IntegrityError:
                    attempts += 1
                    self.donation_code = ""
                    if attempts >= 5:
                        raise
            return
        super().save(*args, **kwargs)

    @property
    def planned_years(self):
        if self.duration in (self.Duration.FORM_FOUR, self.Duration.COLLEGE):
            return 4
        return self.duration_years or 1

    @property
    def duration_label(self):
        if self.duration == self.Duration.FORM_FOUR:
            return "Until Form Four"
        if self.duration == self.Duration.COLLEGE:
            return "Until College"
        years = self.duration_years or 1
        return f"{years} year{'s' if years != 1 else ''}"

    @property
    def remaining_months(self):
        if not self.end_date:
            return None
        today = timezone.localdate()
        if self.end_date <= today:
            return 0
        months = (self.end_date.year - today.year) * 12 + (self.end_date.month - today.month)
        if self.end_date.day < today.day:
            months -= 1
        return max(0, months)

    @property
    def remaining_label(self):
        months = self.remaining_months
        if months is None:
            return f"{self.planned_years} years (estimated)"
        if months <= 0:
            return "No time left"
        years, rest = divmod(months, 12)
        parts = []
        if years:
            parts.append(f"{years} year{'s' if years != 1 else ''}")
        if rest:
            parts.append(f"{rest} month{'s' if rest != 1 else ''}")
        return ", ".join(parts) + " left"

    def approve(self, user):
        self.status = self.Status.ACTIVE
        self.approved_by = user
        self.approved_at = timezone.now()
        self.start_date = timezone.localdate()
        self.end_date = _add_months(self.start_date, self.planned_years * 12)
        self.save(
            update_fields=[
                "status",
                "approved_by",
                "approved_at",
                "start_date",
                "end_date",
            ]
        )

    def extend(self, years=1):
        self.duration = self.Duration.OTHER
        self.duration_years = (self.duration_years or self.planned_years) + years
        if self.end_date:
            self.end_date = _add_months(self.end_date, years * 12)
        if self.status == self.Status.COMPLETED:
            self.status = self.Status.ACTIVE
        self.save(update_fields=["duration", "duration_years", "end_date", "status"])
        return True

    def record_payment(self, *, transaction_id="", status="success"):
        return DonationTransaction.objects.create(
            sponsorship=self,
            amount=self.amount_per_month,
            payment_method=self.payment_method,
            transaction_id=transaction_id or "",
            status=status,
        )


class FullSponsorshipRequest(models.Model):
    """A request to fully sponsor a child as a guardian."""

    class GuardianRelationship(models.TextChoices):
        PARENT = "parent", "Parent"
        GUARDIAN = "guardian", "Guardian"
        SPONSOR = "sponsor", "Sponsor"

    class Duration(models.TextChoices):
        FORM_4 = "form_4", "Until Form Four"
        FORM_6 = "form_6", "Until Form Six"
        COLLEGE = "college", "Until College"

    class Status(models.TextChoices):
        PENDING_APPROVAL = "pending_approval", "Pending approval"
        ACTIVE = "active", "Active"
        REJECTED = "rejected", "Rejected"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    child = models.ForeignKey(
        "children.Child",
        on_delete=models.PROTECT,
        related_name="full_sponsorship_requests",
    )
    sponsor_name = models.CharField(max_length=120)
    sponsor_email = models.EmailField()
    sponsor_phone = models.CharField(max_length=40)
    sponsor_address = models.TextField(blank=True, default="")
    guardian_relationship = models.CharField(
        max_length=12,
        choices=GuardianRelationship.choices,
        default=GuardianRelationship.SPONSOR,
    )
    duration = models.CharField(
        max_length=12, choices=Duration.choices, default=Duration.FORM_4
    )
    amount_per_month = models.PositiveIntegerField(default=50000)
    payment_method = models.CharField(
        max_length=20,
        choices=Order.PaymentMethod.choices,
        default=Order.PaymentMethod.MOBILE_MONEY,
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING_APPROVAL, db_index=True
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_full_sponsorships",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "full sponsorship request"
        verbose_name_plural = "full sponsorship requests"

    def __str__(self):
        return f"{self.sponsor_name} for {self.child}"

    @property
    def duration_label(self):
        return self.get_duration_display()

    @property
    def child_name(self):
        return self.child.full_name or self.child.name
