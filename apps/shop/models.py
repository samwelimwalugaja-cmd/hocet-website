from django.db import models
from django.templatetags.static import static
from django.urls import reverse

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


class Order(SoftDeleteModel):
    class PaymentMethod(models.TextChoices):
        BANK = "bank", "Benki (NMB)"
        MOBILE = "mobile", "Lipa Namba (Airtel)"

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="orders")
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40)
    address = models.TextField()
    preferred_date = models.DateField()
    quantity = models.PositiveIntegerField(default=1)
    unit_type = models.CharField(
        max_length=10, choices=Product.Unit.choices, default=Product.Unit.KILO
    )
    unit_price = models.PositiveIntegerField(default=0)
    total_price = models.PositiveIntegerField(default=0)
    payment_method = models.CharField(max_length=10, choices=PaymentMethod.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    is_fulfilled = models.BooleanField(default=False)
    notified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "order"
        verbose_name_plural = "orders"

    def __str__(self):
        return f"{self.full_name} — {self.product.title}"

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
