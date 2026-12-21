from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.core.content import UI
from apps.core.models import PaymentSettings

from .models import Order, Product


class ShopPagesTests(TestCase):
    def test_all_shop_pages_load(self):
        for name in ("list", "farm", "livestock", "merchandise"):
            with self.subTest(page=name):
                response = self.client.get(reverse(f"shop:{name}"))
                self.assertEqual(response.status_code, 200)

    def test_shop_page_shows_donate_call_to_action(self):
        response = self.client.get(reverse("shop:list"))
        self.assertContains(response, str(UI["support_hocet"]))

    def test_navbar_contains_shop_link_in_get_involved(self):
        response = self.client.get("/")
        self.assertContains(response, reverse("shop:list"))
        self.assertContains(response, reverse("news:list"))
        self.assertNotContains(response, reverse("shop:farm"))
        self.assertNotContains(response, reverse("shop:livestock"))
        self.assertNotContains(response, reverse("shop:merchandise"))


class ProductOrderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Test Goats",
            slug="test-goats",
            category=Product.Category.LIVESTOCK,
            summary="Goats from the school project.",
            description="Students learn to care for goats.",
            impact="Every purchase supports the children.",
            image="img/shop/livestock.jpg",
        )

    def test_product_detail_page_loads(self):
        response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.title)
        self.assertContains(response, reverse("shop:checkout", kwargs={"pk": self.product.pk}))
        self.assertContains(response, str(UI["choose_unit"]))
        self.assertContains(response, str(UI["total_price"]))

    def test_checkout_page_shows_payment_methods(self):
        response = self.client.get(reverse("shop:checkout", kwargs={"pk": self.product.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "NMB")
        self.assertContains(response, "+255 784 396 560")
        self.assertContains(response, "Benki (NMB)")
        self.assertContains(response, "Lipa Namba (Airtel)")

    def test_order_form_creates_order(self):
        response = self.client.post(
            reverse("shop:checkout", kwargs={"pk": self.product.pk}),
            {
                "unit": "piece",
                "quantity": 2,
                "full_name": "Jane Doe",
                "phone": "+255700000001",
                "address": "Dar es Salaam, Kinondoni, Hananasif",
                "preferred_date": "2026-12-01",
                "payment_method": "mobile",
            },
        )
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(full_name="Jane Doe")
        self.assertEqual(order.product, self.product)
        self.assertEqual(order.payment_method, "mobile")
        self.assertEqual(order.quantity, 2)
        self.assertEqual(order.unit, "piece")
        self.assertRedirects(
            response, reverse("shop:order_success", kwargs={"pk": order.pk})
        )

    def test_order_total_is_calculated_server_side(self):
        self.product.unit_prices = {"tray": 8500}
        self.product.allowed_units = ["tray"]
        self.product.save(update_fields=["unit_prices", "allowed_units"])
        response = self.client.post(
            reverse("shop:checkout", kwargs={"pk": self.product.pk}),
            {
                "unit": "tray",
                "quantity": 3,
                "full_name": "Amina Ali",
                "phone": "+255700000003",
                "address": "Dar es Salaam, Ilala, Kariakoo",
                "preferred_date": "2026-12-02",
                "payment_method": "bank",
            },
        )
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(full_name="Amina Ali")
        self.assertEqual(order.unit_price, 8500)
        self.assertEqual(order.total_price, 25500)

    def test_order_rejects_invalid_unit_for_product(self):
        response = self.client.post(
            reverse("shop:checkout", kwargs={"pk": self.product.pk}),
            {
                "unit": "tray",
                "quantity": 1,
                "full_name": "Invalid Unit",
                "phone": "+255700000004",
                "address": "Dar es Salaam",
                "preferred_date": "2026-12-03",
                "payment_method": "bank",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Order.objects.filter(full_name="Invalid Unit").exists())

    def test_eggs_use_tray_only_not_kilo(self):
        eggs = Product.objects.get(slug="mayai")
        self.assertEqual(
            [option["value"] for option in eggs.unit_options], ["tray"]
        )
        self.assertEqual(eggs.price_for("kilo"), 0)

    def test_vegetables_are_sold_by_kilo_or_pack(self):
        for slug in ("nyanya", "biringanya", "spinachi"):
            with self.subTest(product=slug):
                product = Product.objects.get(slug=slug)
                self.assertEqual(
                    [option["value"] for option in product.unit_options],
                    ["kilo", "pack"],
                )

    def test_livestock_is_sold_by_pieces(self):
        for slug in ("nguruwe", "ngombe"):
            with self.subTest(product=slug):
                product = Product.objects.get(slug=slug)
                self.assertEqual(
                    [option["value"] for option in product.unit_options], ["piece"]
                )

    def test_staff_sees_orders_in_dashboard(self):
        Order.objects.create(
            product=self.product,
            full_name="John Doe",
            phone="+255700000002",
            address="Dar es Salaam",
            preferred_date="2026-12-01",
            payment_method="bank",
        )
        staff = get_user_model().objects.create_user(
            username="shopstaff", password="TestPass123!", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(reverse("dashboard:order_list"))
        self.assertContains(response, "John Doe")
        self.assertContains(response, self.product.title)

    def test_allowed_unit_without_price_still_appears(self):
        self.product.allowed_units = ["kilo", "piece"]
        self.product.unit_type = "kilo"
        self.product.unit_prices = {"piece": 25000}
        self.product.save(update_fields=["allowed_units", "unit_prices", "unit_type"])
        self.assertEqual(
            [option["value"] for option in self.product.unit_options],
            ["kilo", "piece"],
        )
        self.assertEqual(self.product.default_unit, "kilo")

    def test_product_page_only_lists_allowed_units(self):
        eggs = Product.objects.get(slug="mayai")
        response = self.client.get(eggs.get_absolute_url())
        self.assertContains(response, "Tray")
        self.assertNotContains(response, "Piece")

        pig = Product.objects.get(slug="nguruwe")
        response = self.client.get(pig.get_absolute_url())
        self.assertContains(response, "Piece")
        self.assertNotContains(response, "Tray")

    def test_order_detail_shows_quantity_with_selected_unit(self):
        order = Order.objects.create(
            product=self.product,
            full_name="Unit Buyer",
            phone="+255700000005",
            address="Dar es Salaam",
            preferred_date="2026-12-04",
            quantity=2,
            unit="piece",
            payment_method="bank",
        )
        staff = get_user_model().objects.create_user(
            username="unitstaff", password="TestPass123!", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(
            reverse("dashboard:order_detail", kwargs={"pk": order.pk})
        )
        self.assertContains(response, "2 Piece")

    def test_delivery_status_shows_school_payment_numbers(self):
        order = Order.objects.create(
            product=self.product,
            full_name="Receipt Buyer",
            phone="+255700000006",
            address="Dar es Salaam",
            preferred_date="2026-12-05",
            quantity=2,
            unit="kilo",
            unit_price=1500,
            total_price=3000,
            payment_method="mobile",
        )
        response = self.client.get(
            reverse("shop:order_success", kwargs={"pk": order.pk})
        )
        payment = PaymentSettings.load()
        self.assertContains(response, "Delivery Status")
        self.assertContains(response, f"#{order.pk}")
        self.assertContains(response, payment.airtel_number)
        self.assertContains(response, payment.nmb_number)
        self.assertContains(response, payment.account_name)
        self.assertContains(response, "2 Kg")

    def test_delivery_status_has_whatsapp_share_and_contact_buttons(self):
        order = Order.objects.create(
            product=self.product,
            full_name="Share Buyer",
            phone="+255700000007",
            address="Dar es Salaam",
            preferred_date="2026-12-06",
            quantity=1,
            unit="piece",
            unit_price=25000,
            total_price=25000,
            payment_method="mobile",
        )
        response = self.client.get(
            reverse("shop:order_success", kwargs={"pk": order.pk})
        )
        self.assertContains(response, "Share Receipt via WhatsApp")
        self.assertContains(response, "https://wa.me/255784396560")
        self.assertContains(response, "Test%20Goats")
        self.assertContains(response, "Contact Us")
        self.assertContains(response, reverse("core:contact"))

    def test_unit_type_drives_the_product_page(self):
        eggs = Product.objects.get(slug="mayai")
        self.assertEqual(eggs.unit_type, "tray")
        response = self.client.get(eggs.get_absolute_url())
        self.assertContains(response, "Tray")
        self.assertNotContains(response, "Piece")

    def test_unit_type_is_prepended_to_allowed_units(self):
        self.product.allowed_units = ["piece"]
        self.product.unit_type = "kilo"
        self.product.save()
        self.assertEqual(self.product.allowed_units, ["kilo", "piece"])
        self.assertEqual(self.product.default_unit, "kilo")

    def test_order_stores_unit_type_and_quantity(self):
        order = Order.objects.create(
            product=self.product,
            full_name="Unit Type Buyer",
            phone="+255700000008",
            address="Dar es Salaam",
            preferred_date="2026-12-07",
            quantity=3,
            unit_type="kilo",
            payment_method="bank",
        )
        self.assertEqual(order.unit_type, "kilo")
        self.assertEqual(order.unit, "kilo")
        self.assertEqual(order.quantity_display, "3 Kg")
