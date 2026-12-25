import json
from datetime import timedelta
from unittest.mock import MagicMock, patch

import requests
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.children.models import Child
from apps.core.content import UI
from apps.core.models import PaymentSettings
from apps.projects.models import DonationPledge, Project

from . import azampay, sms
from .forms import CardDetailsForm, luhn_is_valid
from .models import (
    CardPayment,
    DonationTransaction,
    Order,
    PaymentTransaction,
    Product,
    RecurringDonation,
    Sponsorship,
)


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
        payment = PaymentSettings.load()
        self.assertContains(response, "Card (Visa/MasterCard)")
        self.assertContains(response, "Mobile Money (Airtel)")
        self.assertContains(response, "Pay with mobile money")
        self.assertNotContains(response, "Bank (NMB)")
        self.assertNotContains(response, "Bank (CRDB)")
        self.assertContains(response, payment.airtel_number)
        self.assertContains(response, 'value="mobile_money"')

    def test_order_form_defaults_to_mobile_money(self):
        response = self.client.get(reverse("shop:checkout", kwargs={"pk": self.product.pk}))
        form = response.context["form"]
        self.assertEqual(form["payment_method"].value(), "mobile_money")
        self.assertNotIn("mno_provider", form.fields)

    def test_order_form_creates_order(self):
        response = self.client.post(
            reverse("shop:checkout", kwargs={"pk": self.product.pk}),
            {
                "unit": "piece",
                "quantity": 2,
                "full_name": "Jane Doe",
                "phone": "+255754000001",
                "address": "Dar es Salaam, Kinondoni, Hananasif",
                "preferred_date": "2026-12-01",
                "payment_method": "mobile_money",
                "mno_provider": "Airtel",
            },
        )
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(full_name="Jane Doe")
        self.assertEqual(order.product, self.product)
        self.assertEqual(order.payment_method, "mobile_money")
        self.assertEqual(order.quantity, 2)
        self.assertEqual(order.unit, "piece")
        self.assertEqual(order.payment_status, Order.PaymentStatus.PENDING)
        self.assertTrue(order.order_number.startswith("HOCET-"))
        self.assertIsNotNone(order.expires_at)
        self.assertEqual(order.transactions.get().provider, "Mpesa")
        self.assertRedirects(
            response, reverse("shop:order_waiting", kwargs={"pk": order.pk})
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
                "phone": "+255754000003",
                "address": "Dar es Salaam, Ilala, Kariakoo",
                "preferred_date": "2026-12-02",
                "payment_method": "mobile_money",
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
                "phone": "+255754000004",
                "address": "Dar es Salaam",
                "preferred_date": "2026-12-03",
                "payment_method": "mobile_money",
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
        order = Order.objects.create(
            product=self.product,
            full_name="John Doe",
            phone="+255700000002",
            address="Dar es Salaam",
            preferred_date="2026-12-01",
            payment_method="mobile_money",
        )
        staff = get_user_model().objects.create_user(
            username="shopstaff", password="TestPass123!", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(reverse("dashboard:order_list"))
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, self.product.title)
        detail = self.client.get(reverse("dashboard:order_detail", kwargs={"pk": order.pk}))
        self.assertContains(detail, self.product.title)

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
            payment_method="mobile_money",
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
            payment_method="mobile_money",
        )
        response = self.client.get(
            reverse("shop:order_success", kwargs={"pk": order.pk})
        )
        payment = PaymentSettings.load()
        self.assertContains(response, "Delivery Status")
        self.assertContains(response, f"#{order.pk}")
        self.assertContains(response, payment.airtel_number)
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
            payment_method="mobile_money",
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
            payment_method="mobile_money",
        )
        self.assertEqual(order.unit_type, "kilo")
        self.assertEqual(order.unit, "kilo")
        self.assertEqual(order.quantity_display, "3 Kg")


class AzamPayPaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Payment Goats",
            slug="payment-goats",
            category=Product.Category.LIVESTOCK,
            summary="Goats.",
            description="Goats.",
            impact="Impact.",
            image="img/shop/livestock.jpg",
        )

    def make_order(self, **kwargs):
        data = {
            "product": self.product,
            "full_name": "Payer One",
            "phone": "+255700000010",
            "address": "Dar es Salaam",
            "preferred_date": "2026-12-01",
            "quantity": 2,
            "unit_type": "piece",
            "unit_price": 5000,
            "total_price": 10000,
            "payment_method": "mobile_money",
        }
        data.update(kwargs)
        return Order.objects.create(**data)

    def callback(self, payload):
        return self.client.post(
            reverse("shop:azampay_callback"),
            data=json.dumps(payload),
            content_type="application/json",
        )

    def initiate(self, order):
        return PaymentTransaction.objects.create(
            order=order,
            external_id=order.order_number,
            amount=order.total_price,
            provider="Airtel",
            status="initiated",
        )

    def test_order_numbers_are_unique(self):
        first = self.make_order()
        second = self.make_order()
        self.assertNotEqual(first.order_number, second.order_number)
        self.assertRegex(first.order_number, r"^HOCET-[A-Z0-9]+-\d{4}-\d{4,}$")

    def test_order_numbers_use_product_code_and_per_product_sequence(self):
        first = self.make_order()
        second = self.make_order()
        self.assertRegex(first.order_number, r"^HOCET-GOAT-\d{4}-0001$")
        self.assertRegex(second.order_number, r"^HOCET-GOAT-\d{4}-0002$")
        tomato = Product.objects.create(
            title="Tomatoes",
            slug="tomatoes-test",
            category=Product.Category.FARM,
            summary="Tomatoes.",
            description="Tomatoes.",
            impact="Impact.",
            image="img/shop/all.jpg",
        )
        other = Order.objects.create(
            product=tomato,
            full_name="Tomato Buyer",
            phone="+255754000100",
            address="Dar es Salaam",
            preferred_date="2026-12-01",
            payment_method=Order.PaymentMethod.MOBILE_MONEY,
        )
        self.assertRegex(other.order_number, r"^HOCET-TOMATO-\d{4}-0001$")

    def test_success_callback_marks_order_paid(self):
        order = self.make_order()
        self.initiate(order)
        response = self.callback(
            {
                "utilityref": order.order_number,
                "transactionstatus": "success",
                "amount": "10000",
                "transactionid": "AZM123",
            }
        )
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.assertEqual(order.azampay_transaction_id, "AZM123")
        self.assertIsNotNone(order.paid_at)

    def test_success_callback_requires_initiated_payment(self):
        order = self.make_order()
        response = self.callback(
            {
                "utilityref": order.order_number,
                "transactionstatus": "success",
                "amount": "10000",
                "transactionid": "AZM-FAKE",
            }
        )
        self.assertEqual(response.status_code, 400)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PENDING)

    def test_callback_rejects_amount_mismatch(self):
        order = self.make_order()
        response = self.callback(
            {
                "utilityref": order.order_number,
                "transactionstatus": "success",
                "amount": "9999",
                "transactionid": "AZM999",
            }
        )
        self.assertEqual(response.status_code, 400)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PENDING)
        self.assertEqual(order.azampay_transaction_id, "")
        self.assertIsNone(order.paid_at)

    def test_callback_is_idempotent(self):
        order = self.make_order()
        self.initiate(order)
        payload = {
            "utilityref": order.order_number,
            "transactionstatus": "success",
            "amount": "10000",
            "transactionid": "AZM123",
        }
        self.callback(payload)
        order.refresh_from_db()
        paid_at = order.paid_at
        payload["transactionid"] = "AZM-SECOND"
        response = self.callback(payload)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.azampay_transaction_id, "AZM123")
        self.assertEqual(order.paid_at, paid_at)

    def test_rejected_callback_marks_order_failed(self):
        order = self.make_order()
        response = self.callback(
            {
                "utilityref": order.order_number,
                "transactionstatus": "rejected",
                "amount": "10000",
                "transactionid": "AZM555",
            }
        )
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.FAILED)
        self.assertIsNone(order.paid_at)

    def test_callback_for_unknown_order_returns_404(self):
        response = self.callback(
            {
                "utilityref": "HOCET-1999-9999",
                "transactionstatus": "success",
                "amount": "10000",
                "transactionid": "AZM0",
            }
        )
        self.assertEqual(response.status_code, 404)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_success_callback_emails_customer(self):
        order = self.make_order(email="payer@example.com")
        self.initiate(order)
        with self.captureOnCommitCallbacks(execute=True):
            self.callback(
                {
                    "utilityref": order.order_number,
                    "transactionstatus": "success",
                    "amount": "10000",
                    "transactionid": "AZM777",
                }
            )
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(order.order_number, mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ["payer@example.com"])

    def test_waiting_page_shows_order(self):
        order = self.make_order()
        response = self.client.get(reverse("shop:order_waiting", kwargs={"pk": order.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, order.order_number)

    def test_receipt_download(self):
        order = self.make_order()
        response = self.client.get(reverse("shop:order_receipt", kwargs={"pk": order.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))
        self.assertIn(order.order_number.encode(), response.content)


    def test_expired_invoice_callback_is_rejected(self):
        order = self.make_order(expires_at=timezone.now() - timedelta(hours=1))
        self.initiate(order)
        response = self.callback(
            {
                "utilityref": order.order_number,
                "transactionstatus": "success",
                "amount": "10000",
                "transactionid": "AZM-EXPIRED",
            }
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("expire", response.json()["message"].lower())
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.FAILED)
        self.assertIsNone(order.paid_at)

    def test_order_lookup_returns_details(self):
        order = self.make_order()
        response = self.client.post(
            reverse("shop:order_lookup"), {"order_number": order.order_number}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["found"])
        self.assertEqual(data["order_number"], order.order_number)
        self.assertEqual(data["product"], self.product.title)
        self.assertFalse(data["expired"])

    def test_order_lookup_unknown_number(self):
        response = self.client.post(
            reverse("shop:order_lookup"), {"order_number": "HOCET-1999-0001"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.json()["found"])
        self.assertIn("not found", response.json()["error"].lower())

    def test_order_lookup_flags_expired_invoice(self):
        order = self.make_order(expires_at=timezone.now() - timedelta(minutes=5))
        response = self.client.post(
            reverse("shop:order_lookup"), {"order_number": order.order_number}
        )
        data = response.json()
        self.assertTrue(data["expired"])
        self.assertIn("expired", data["message"].lower())

    def test_waiting_page_shows_expired_invoice(self):
        order = self.make_order(expires_at=timezone.now() - timedelta(minutes=5))
        response = self.client.get(reverse("shop:order_waiting", kwargs={"pk": order.pk}))
        self.assertContains(response, "expired")
        self.assertContains(response, reverse("shop:checkout", kwargs={"pk": self.product.pk}))

    def test_waiting_page_has_countdown_for_pending_invoice(self):
        order = self.make_order(expires_at=timezone.now() + timedelta(days=2))
        response = self.client.get(reverse("shop:order_waiting", kwargs={"pk": order.pk}))
        self.assertContains(response, "data-countdown")
        self.assertContains(response, "Check Status")


class PhoneProviderDetectionTests(TestCase):
    def test_provider_is_detected_from_prefix(self):
        cases = {
            "+255754000001": "Mpesa",
            "0788123456": "Airtel",
            "0712123456": "Tigo",
            "0612123456": "Halopesa",
            "0632123456": "TTCL",
            "0700123456": "",
            "12345": "",
        }
        for phone, provider in cases.items():
            with self.subTest(phone=phone):
                self.assertEqual(azampay.provider_for_phone(phone), provider)

    def test_provider_labels(self):
        self.assertEqual(azampay.provider_label("Mpesa"), "M-Pesa")
        self.assertEqual(azampay.provider_label("Airtel"), "Airtel Money")


class CheckoutPhoneValidationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Phone Goats",
            slug="phone-goats",
            category=Product.Category.LIVESTOCK,
            summary="Goats.",
            description="Goats.",
            impact="Impact.",
            image="img/shop/livestock.jpg",
        )

    def post_order(self, phone, method="mobile_money"):
        return self.client.post(
            reverse("shop:checkout", kwargs={"pk": self.product.pk}),
            {
                "unit": "piece",
                "quantity": 1,
                "full_name": "Phone Buyer",
                "phone": phone,
                "address": "Dar es Salaam",
                "preferred_date": "2026-12-01",
                "payment_method": method,
            },
        )

    def test_checkout_rejects_unknown_mobile_prefix(self):
        response = self.post_order("+255700000001")
        self.assertEqual(response.status_code, 200)
        self.assertIn("phone", response.context["form"].errors)
        self.assertFalse(Order.objects.filter(full_name="Phone Buyer").exists())


class InvoicePdfTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Invoice Maize",
            slug="invoice-maize",
            category=Product.Category.FARM,
            summary="Maize.",
            description="Maize.",
            impact="Impact.",
            image="img/shop/all.jpg",
        )

    def make_order(self, **kwargs):
        data = {
            "product": self.product,
            "full_name": "Invoice Buyer",
            "phone": "+255754000222",
            "address": "Dar es Salaam",
            "preferred_date": "2026-12-01",
            "unit_price": 1200,
            "total_price": 2400,
            "payment_method": Order.PaymentMethod.MOBILE_MONEY,
        }
        data.update(kwargs)
        return Order.objects.create(**data)

    def test_invoice_pdf_is_inline_and_downloadable(self):
        order = self.make_order()
        url = reverse("shop:order_invoice", kwargs={"order_number": order.order_number})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("inline", response["Content-Disposition"])
        self.assertTrue(response.content.startswith(b"%PDF"))
        self.assertIn(order.order_number.encode(), response.content)
        download = self.client.get(url + "?download=1")
        self.assertIn("attachment", download["Content-Disposition"])

    def test_invoice_unknown_number_returns_404(self):
        response = self.client.get(
            reverse("shop:order_invoice", kwargs={"order_number": "HOCET-NOPE-1999-0001"})
        )
        self.assertEqual(response.status_code, 404)

    def test_waiting_page_links_to_invoice(self):
        order = self.make_order()
        response = self.client.get(reverse("shop:order_waiting", kwargs={"pk": order.pk}))
        self.assertContains(
            response,
            reverse("shop:order_invoice", kwargs={"order_number": order.order_number}),
        )


class StaffOrderManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Staff Goats",
            slug="staff-goats",
            category=Product.Category.LIVESTOCK,
            summary="Goats.",
            description="Goats.",
            impact="Impact.",
            image="img/shop/livestock.jpg",
        )
        cls.staff = get_user_model().objects.create_user(
            username="orders.staff", password="TestPass123!", is_staff=True
        )

    def make_order(self, **kwargs):
        data = {
            "product": self.product,
            "full_name": "Staff Buyer",
            "phone": "+255700000020",
            "address": "Dar es Salaam",
            "preferred_date": "2026-12-01",
            "unit_price": 5000,
            "total_price": 5000,
            "payment_method": "mobile_money",
        }
        data.update(kwargs)
        return Order.objects.create(**data)

    def test_staff_can_mark_paid_then_process_and_deliver(self):
        order = self.make_order(payment_method=Order.PaymentMethod.CARD)
        self.client.force_login(self.staff)
        self.client.post(reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk}))
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.client.post(
            reverse("dashboard:order_status", kwargs={"pk": order.pk, "status": "processing"})
        )
        order.refresh_from_db()
        self.assertEqual(order.fulfillment_status, Order.FulfillmentStatus.PROCESSING)
        self.client.post(
            reverse("dashboard:order_status", kwargs={"pk": order.pk, "status": "delivered"})
        )
        order.refresh_from_db()
        self.assertEqual(order.fulfillment_status, Order.FulfillmentStatus.DELIVERED)
        self.assertTrue(order.is_fulfilled)

    def test_unpaid_order_cannot_be_processed(self):
        order = self.make_order()
        self.client.force_login(self.staff)
        self.client.post(
            reverse("dashboard:order_status", kwargs={"pk": order.pk, "status": "processing"})
        )
        order.refresh_from_db()
        self.assertEqual(order.fulfillment_status, Order.FulfillmentStatus.PENDING)

    def test_order_list_shows_payment_details(self):
        order = self.make_order()
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:order_list"))
        self.assertContains(response, order.order_number)
        self.assertContains(response, "Pending")

    def test_confirm_card_payment_sends_sms(self):
        order = self.make_order(
            payment_method=Order.PaymentMethod.CARD,
            payment_status=Order.PaymentStatus.PENDING,
        )
        self.client.force_login(self.staff)
        with patch("apps.shop.notifications.send_sms", return_value=True) as sms:
            self.client.post(reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk}))
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.assertTrue(order.sms_sent)
        sms.assert_called_once()
        phone, message = sms.call_args.args
        self.assertEqual(phone, order.phone)
        self.assertIn(order.order_number, message)
        self.assertIn("TZS 5,000", message)
        self.assertIn("Thank you for choosing HOCET", message)

    def test_sms_sent_stays_false_when_gateway_fails(self):
        order = self.make_order(
            payment_method=Order.PaymentMethod.CARD,
            payment_status=Order.PaymentStatus.PENDING,
        )
        self.client.force_login(self.staff)
        with patch("apps.shop.notifications.send_sms", return_value=False):
            self.client.post(reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk}))
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.assertFalse(order.sms_sent)

    def test_confirm_payment_is_rejected_for_mobile_money(self):
        order = self.make_order(
            payment_method=Order.PaymentMethod.MOBILE_MONEY,
            payment_status=Order.PaymentStatus.PENDING,
        )
        self.client.force_login(self.staff)
        self.client.post(reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk}))
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PENDING)

    def test_needs_confirmation_filter_lists_only_card_pending_orders(self):
        card_pending = self.make_order(
            payment_method=Order.PaymentMethod.CARD,
            payment_status=Order.PaymentStatus.PENDING,
        )
        card_notified = self.make_order(
            full_name="Notified Buyer",
            payment_method=Order.PaymentMethod.CARD,
            payment_status=Order.PaymentStatus.PENDING_CONFIRMATION,
        )
        mobile_pending = self.make_order(
            full_name="Mobile Buyer",
            payment_method=Order.PaymentMethod.MOBILE_MONEY,
            payment_status=Order.PaymentStatus.PENDING,
        )
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:order_list") + "?needs_confirmation=1")
        listed = {order.pk for order in response.context["orders"]}
        self.assertEqual(listed, {card_pending.pk, card_notified.pk})
        self.assertNotIn(mobile_pending.pk, listed)



class PendingConfirmationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Pending Goats",
            slug="pending-goats",
            category=Product.Category.LIVESTOCK,
            summary="Goats.",
            description="Goats.",
            impact="Impact.",
            image="img/shop/livestock.jpg",
        )
        cls.staff = get_user_model().objects.create_user(
            username="pending.staff", password="TestPass123!", is_staff=True
        )

    def make_order(self, **kwargs):
        data = {
            "product": self.product,
            "full_name": "Pending Buyer",
            "phone": "+255754000099",
            "address": "Dar es Salaam",
            "preferred_date": "2026-12-01",
            "unit_price": 5000,
            "total_price": 5000,
            "payment_method": Order.PaymentMethod.CARD,
        }
        data.update(kwargs)
        return Order.objects.create(**data)

    def test_notify_paid_sets_pending_confirmation(self):
        order = self.make_order()
        response = self.client.post(
            reverse("shop:order_notify_paid"), {"order_number": order.order_number}
        )
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PENDING_CONFIRMATION)

    def test_notify_paid_json_response(self):
        order = self.make_order()
        response = self.client.post(
            reverse("shop:order_notify_paid"),
            {"order_number": order.order_number},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])
        self.assertEqual(response.json()["payment_status"], "pending_confirmation")

    def test_lookup_includes_notify_flag(self):
        order = self.make_order()
        response = self.client.post(
            reverse("shop:order_lookup"), {"order_number": order.order_number}
        )
        data = response.json()
        self.assertNotIn("bank_reference", data)
        self.assertTrue(data["can_notify"])

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_staff_confirm_card_payment_sends_email(self):
        order = self.make_order(
            email="cardbuyer@example.com",
            payment_status=Order.PaymentStatus.PENDING_CONFIRMATION,
        )
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk})
        )
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.assertIsNotNone(order.paid_at)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["cardbuyer@example.com"])


class SakuraSmsTests(TestCase):
    @override_settings(SAKURA_SMS_API_KEY="")
    def test_sms_is_skipped_without_api_key(self):
        with patch("apps.shop.sms.requests.post") as post:
            self.assertFalse(sms.send_sms("+255754000001", "Habari"))
        post.assert_not_called()

    @override_settings(SAKURA_SMS_API_KEY="sk_test_123", SAKURA_SMS_TEST_MODE=False)
    def test_sms_posts_to_sakura_and_returns_true_on_201(self):
        response = MagicMock(status_code=201)
        with patch("apps.shop.sms.requests.post", return_value=response) as post:
            self.assertTrue(sms.send_sms("+255754000001", "Habari"))
        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://sakurasms.com/api/v1/messages")
        self.assertEqual(
            kwargs["json"],
            {"to": "+255754000001", "sender": "HOCET", "message": "Habari"},
        )
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer sk_test_123")
        self.assertEqual(kwargs["headers"]["Content-Type"], "application/json")

    @override_settings(SAKURA_SMS_API_KEY="sk_test_123", SAKURA_SMS_TEST_MODE=True)
    def test_test_mode_adds_query_parameter(self):
        response = MagicMock(status_code=201)
        with patch("apps.shop.sms.requests.post", return_value=response) as post:
            sms.send_sms("+255754000001", "Habari")
        self.assertTrue(post.call_args.args[0].endswith("?test=true"))

    @override_settings(SAKURA_SMS_API_KEY="sk_test_123")
    def test_http_errors_return_false(self):
        for code in (402, 422, 401, 500):
            with self.subTest(code=code):
                response = MagicMock(status_code=code, text="error")
                with patch("apps.shop.sms.requests.post", return_value=response):
                    self.assertFalse(sms.send_sms("+255754000001", "Habari"))

    @override_settings(SAKURA_SMS_API_KEY="sk_test_123")
    def test_network_error_returns_false(self):
        with patch("apps.shop.sms.requests.post", side_effect=requests.RequestException("boom")):
            self.assertFalse(sms.send_sms("+255754000001", "Habari"))


class CardPaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Card Maize",
            slug="card-maize",
            category=Product.Category.FARM,
            summary="Maize.",
            description="Maize.",
            impact="Impact.",
            image="img/shop/all.jpg",
        )
        cls.staff = get_user_model().objects.create_user(
            username="card.staff", password="TestPass123!", is_staff=True
        )

    def valid_card_data(self, **kwargs):
        expiry = timezone.localdate() + timedelta(days=400)
        data = {
            "card_number": "4242 4242 4242 4242",
            "expiry": expiry.strftime("%m/%y"),
            "cvv": "123",
            "card_holder_name": "Jane Doe",
        }
        data.update(kwargs)
        return data

    def post_checkout(self, **overrides):
        data = {
            "unit": "kilo",
            "quantity": 1,
            "full_name": "Card Buyer",
            "phone": "+255754000333",
            "address": "Dar es Salaam",
            "preferred_date": "2026-12-01",
            "payment_method": "card",
        }
        data.update(self.valid_card_data())
        data.update(overrides)
        return self.client.post(
            reverse("shop:checkout", kwargs={"pk": self.product.pk}), data
        )

    def test_luhn_validation(self):
        self.assertTrue(luhn_is_valid("4242424242424242"))
        self.assertTrue(luhn_is_valid("5555555555554444"))
        self.assertFalse(luhn_is_valid("4242424242424241"))

    def test_card_form_rejects_expired_card(self):
        form = CardDetailsForm(data=self.valid_card_data(expiry="01/20"))
        self.assertFalse(form.is_valid())
        self.assertIn("expiry", form.errors)

    def test_card_form_accepts_valid_card(self):
        form = CardDetailsForm(data=self.valid_card_data())
        self.assertTrue(form.is_valid())
        self.assertEqual(form.last4, "4242")
        self.assertEqual(form.brand, "Visa")

    def test_checkout_page_shows_card_option_and_fields(self):
        response = self.client.get(reverse("shop:checkout", kwargs={"pk": self.product.pk}))
        self.assertContains(response, "Card (Visa/MasterCard)")
        self.assertContains(response, 'name="card_number"')
        self.assertContains(response, 'name="card_holder_name"')

    def test_card_checkout_creates_order_and_safe_card_payment(self):
        response = self.post_checkout()
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(full_name="Card Buyer")
        card_payment = order.card_payments.get()
        self.assertEqual(card_payment.last4, "4242")
        self.assertEqual(card_payment.card_holder_name, "Jane Doe")
        self.assertEqual(card_payment.status, CardPayment.Status.PENDING)
        for value in card_payment.__dict__.values():
            self.assertNotIn("4242424242424242", str(value))
        self.assertRedirects(
            response, reverse("shop:order_waiting", kwargs={"pk": order.pk})
        )

    def test_card_checkout_rejects_invalid_card_number(self):
        response = self.post_checkout(card_number="4242424242424241")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Order.objects.filter(full_name="Card Buyer").exists())

    def test_donation_card_creates_linked_card_payment(self):
        project = Project.objects.first()
        self.assertIsNotNone(project)
        data = {
            "name": "Card Donor",
            "email": "donor@example.com",
            "phone": "+255754000444",
            "amount": 20000,
            "payment_method": "card",
        }
        data.update(self.valid_card_data())
        response = self.client.post(reverse("core:donation_form"), data)
        self.assertEqual(response.status_code, 302)
        pledge = DonationPledge.objects.get(name="Card Donor")
        card_payment = pledge.card_payments.get()
        self.assertEqual(card_payment.last4, "4242")

    def test_staff_confirms_card_payment_and_marks_order_paid(self):
        order = Order.objects.create(
            product=self.product,
            full_name="Card Staff Buyer",
            phone="+255754000555",
            address="Dar es Salaam",
            preferred_date="2026-12-01",
            unit_price=5000,
            total_price=5000,
            payment_method=Order.PaymentMethod.CARD,
        )
        card_payment = CardPayment.objects.create(
            order=order,
            last4="4242",
            card_holder_name="Card Staff Buyer",
            expiry_month=12,
            expiry_year=2030,
            amount=5000,
        )
        self.client.force_login(self.staff)
        with patch("apps.dashboard.views.send_order_confirmation_sms", return_value=True), patch(
            "apps.dashboard.views.send_payment_confirmation_email", return_value=True
        ):
            self.client.post(
                reverse("dashboard:card_payment_confirm", kwargs={"pk": card_payment.pk})
            )
        card_payment.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual(card_payment.status, CardPayment.Status.SUCCESS)
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)


class RecurringDonationTests(TestCase):
    def make_recurring(self, **kwargs):
        data = {
            "donor_name": "Monthly Donor",
            "donor_email": "monthly@example.com",
            "donor_phone": "+255754000777",
            "amount": 10000,
            "duration_months": 6,
            "payment_method": Order.PaymentMethod.CARD,
        }
        data.update(kwargs)
        return RecurringDonation.objects.create(**data)

    def test_donation_code_format_and_sequence(self):
        first = self.make_recurring()
        second = self.make_recurring()
        self.assertRegex(first.donation_code, r"^HOCET-DON-\d{4}-0001$")
        self.assertRegex(second.donation_code, r"^HOCET-DON-\d{4}-0002$")

    def test_months_remaining_and_extend(self):
        donation = self.make_recurring(duration_months=3)
        self.assertEqual(donation.months_remaining, 3)
        self.assertTrue(donation.extend(2))
        donation.refresh_from_db()
        self.assertEqual(donation.duration_months, 5)

    def test_ongoing_donation_cannot_be_extended(self):
        donation = self.make_recurring(duration_months=None)
        self.assertIsNone(donation.months_remaining)
        self.assertEqual(donation.duration_label, "Ongoing")
        self.assertFalse(donation.extend(1))

    def test_record_payment_expires_completed_donation(self):
        donation = self.make_recurring(duration_months=2)
        donation.record_payment(transaction_id="T1")
        donation.record_payment(transaction_id="T2")
        donation.refresh_from_db()
        self.assertEqual(donation.months_paid, 2)
        self.assertEqual(donation.status, RecurringDonation.Status.EXPIRED)

    def test_donate_page_shows_recurring_form(self):
        response = self.client.get(reverse("core:donate"))
        self.assertContains(response, "Recurring Donation")
        self.assertContains(response, "Start Recurring Donation")
        self.assertContains(response, "Check My Recurring Donation")

    def test_start_recurring_donation_shows_code(self):
        response = self.client.post(
            reverse("core:donate"),
            {
                "form_type": "recurring",
                "donor_name": "New Monthly Donor",
                "donor_email": "new@example.com",
                "donor_phone": "+255754000888",
                "amount": 50000,
                "duration_months": "12",
                "payment_method": "mobile_money",
            },
            follow=True,
        )
        donation = RecurringDonation.objects.get(donor_name="New Monthly Donor")
        self.assertEqual(donation.duration_months, 12)
        self.assertContains(response, donation.donation_code)
        self.assertEqual(donation.transactions.count(), 1)

    def test_lookup_and_extend_and_cancel(self):
        donation = self.make_recurring(duration_months=6)
        response = self.client.post(
            reverse("shop:recurring_lookup"), {"donation_code": donation.donation_code}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["found"])
        self.assertEqual(data["amount"], "10,000")
        self.assertTrue(data["can_extend"])

        response = self.client.post(
            reverse("shop:recurring_action"),
            {"donation_code": donation.donation_code, "action": "extend"},
        )
        donation.refresh_from_db()
        self.assertEqual(donation.duration_months, 7)
        self.assertTrue(response.json()["ok"])

        self.client.post(
            reverse("shop:recurring_action"),
            {"donation_code": donation.donation_code, "action": "cancel"},
        )
        donation.refresh_from_db()
        self.assertEqual(donation.status, RecurringDonation.Status.CANCELLED)

    def test_lookup_unknown_code(self):
        response = self.client.post(
            reverse("shop:recurring_lookup"), {"donation_code": "HOCET-DON-1999-0001"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.json()["found"])

    def test_azampay_callback_confirms_recurring_payment(self):
        donation = self.make_recurring(duration_months=3)
        DonationTransaction.objects.create(
            recurring_donation=donation,
            amount=donation.amount,
            payment_method=donation.payment_method,
            status=DonationTransaction.Status.INITIATED,
        )
        response = self.client.post(
            reverse("shop:azampay_callback"),
            data=json.dumps(
                {
                    "utilityref": donation.donation_code,
                    "transactionstatus": "success",
                    "amount": "10000",
                    "transactionid": "AZM-DON-1",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        donation.refresh_from_db()
        self.assertEqual(donation.months_paid, 1)
        self.assertEqual(
            donation.transactions.first().transaction_id, "AZM-DON-1"
        )

    def test_azampay_callback_rejects_recurring_amount_mismatch(self):
        donation = self.make_recurring()
        DonationTransaction.objects.create(
            recurring_donation=donation,
            amount=donation.amount,
            payment_method=donation.payment_method,
            status=DonationTransaction.Status.INITIATED,
        )
        response = self.client.post(
            reverse("shop:azampay_callback"),
            data=json.dumps(
                {
                    "utilityref": donation.donation_code,
                    "transactionstatus": "success",
                    "amount": "9999",
                    "transactionid": "AZM-DON-2",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        donation.refresh_from_db()
        self.assertEqual(donation.months_paid, 0)

    def test_staff_can_pause_and_record_recurring_payment(self):
        donation = self.make_recurring(duration_months=6)
        staff = get_user_model().objects.create_user(
            username="recurring.staff", password="TestPass123!", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(reverse("dashboard:recurring_donation_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, donation.donation_code)

        self.client.post(
            reverse("dashboard:recurring_donation_action", kwargs={"pk": donation.pk}),
            {"action": "pause"},
        )
        donation.refresh_from_db()
        self.assertEqual(donation.status, RecurringDonation.Status.PAUSED)

        self.client.post(
            reverse("dashboard:recurring_donation_action", kwargs={"pk": donation.pk}),
            {"action": "record-payment", "transaction_id": "REF-1"},
        )
        donation.refresh_from_db()
        self.assertEqual(donation.months_paid, 1)


class SponsorshipTests(TestCase):
    def make_sponsorship(self, **kwargs):
        child = kwargs.pop("child", None)
        if child is None:
            index = Child.objects.count() + 1
            child = Child.objects.create(
                name="Test Child",
                full_name="Test Child",
                slug=f"test-child-{index}",
            )
        data = {
            "child": child,
            "sponsor_name": "Sponsor One",
            "sponsor_email": "one@example.com",
            "sponsor_phone": "+255754000111",
            "sponsor_relationship": "sponsor",
            "sponsorship_type": "full",
            "duration": "form_four",
            "amount_per_month": 30000,
            "payment_method": "mobile_money",
        }
        data.update(kwargs)
        return Sponsorship.objects.create(**data)

    def staff_user(self):
        return get_user_model().objects.create_user(
            username="sponsorship.staff", password="TestPass123!", is_staff=True
        )

    def post_request(self, **overrides):
        data = {
            "form_type": "sponsorship",
            "child_slug": "neema",
            "sponsor_name": "Full Sponsor",
            "sponsor_email": "sponsor@example.com",
            "sponsor_phone": "+255754000999",
            "sponsor_address": "Dar es Salaam",
            "sponsor_relationship": "guardian",
            "sponsorship_type": "full",
            "duration": "form_four",
            "amount_per_month": 50000,
            "payment_method": "mobile_money",
        }
        data.update(overrides)
        return self.client.post(reverse("core:sponsor_child"), data, follow=True)

    def test_sponsor_page_shows_full_sponsorship_form(self):
        response = self.client.get(reverse("core:sponsor_child"))
        self.assertContains(response, "Full Sponsorship")
        self.assertContains(response, "Submit Sponsorship Request")
        self.assertContains(response, "Check My Sponsorship")

    def test_request_creates_pending_sponsorship_with_code(self):
        response = self.post_request()
        sponsorship = Sponsorship.objects.get(sponsor_name="Full Sponsor")
        self.assertRegex(sponsorship.donation_code, r"^HOCET-SPO-\d{4}-0001$")
        self.assertEqual(sponsorship.status, Sponsorship.Status.PENDING_APPROVAL)
        self.assertEqual(sponsorship.child.slug, "neema")
        self.assertEqual(sponsorship.transactions.count(), 1)
        self.assertContains(response, sponsorship.donation_code)

    def test_donation_code_sequence(self):
        first = self.make_sponsorship()
        second = self.make_sponsorship()
        self.assertTrue(first.donation_code.endswith("-0001"))
        self.assertTrue(second.donation_code.endswith("-0002"))

    def test_staff_approves_request_and_notifies_sponsor(self):
        sponsorship = self.make_sponsorship()
        staff = self.staff_user()
        self.client.force_login(staff)
        with patch(
            "apps.dashboard.views.send_sponsorship_approval_email", return_value=True
        ) as email, patch(
            "apps.dashboard.views.send_sponsorship_approval_sms", return_value=True
        ) as sms_send:
            self.client.post(
                reverse("dashboard:sponsorship_action", kwargs={"pk": sponsorship.pk}),
                {"action": "approve"},
            )
        sponsorship.refresh_from_db()
        self.assertEqual(sponsorship.status, Sponsorship.Status.ACTIVE)
        self.assertEqual(sponsorship.approved_by, staff)
        self.assertIsNotNone(sponsorship.approved_at)
        self.assertIsNotNone(sponsorship.end_date)
        email.assert_called_once()
        sms_send.assert_called_once()

    def test_staff_rejects_request(self):
        sponsorship = self.make_sponsorship()
        self.client.force_login(self.staff_user())
        self.client.post(
            reverse("dashboard:sponsorship_action", kwargs={"pk": sponsorship.pk}),
            {"action": "reject"},
        )
        sponsorship.refresh_from_db()
        self.assertEqual(sponsorship.status, Sponsorship.Status.CANCELLED)

    def test_lookup_extend_and_cancel(self):
        staff = self.staff_user()
        sponsorship = self.make_sponsorship()
        sponsorship.approve(staff)

        response = self.client.post(
            reverse("shop:sponsorship_lookup"),
            {"donation_code": sponsorship.donation_code},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["found"])
        self.assertEqual(data["child_name"], "Test Child")

        self.client.post(
            reverse("shop:sponsorship_action"),
            {"donation_code": sponsorship.donation_code, "action": "extend"},
        )
        sponsorship.refresh_from_db()
        self.assertEqual(sponsorship.duration, Sponsorship.Duration.OTHER)

        self.client.post(
            reverse("shop:sponsorship_action"),
            {"donation_code": sponsorship.donation_code, "action": "cancel"},
        )
        sponsorship.refresh_from_db()
        self.assertEqual(sponsorship.status, Sponsorship.Status.CANCELLED)

    def test_lookup_unknown_code(self):
        response = self.client.post(
            reverse("shop:sponsorship_lookup"),
            {"donation_code": "HOCET-SPO-1999-0001"},
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.json()["found"])

    def test_callback_marks_sponsorship_transaction_success(self):
        sponsorship = self.make_sponsorship()
        transaction_record = sponsorship.record_payment(status="initiated")
        response = self.client.post(
            reverse("shop:azampay_callback"),
            data=json.dumps(
                {
                    "utilityref": sponsorship.donation_code,
                    "transactionstatus": "success",
                    "amount": "30000",
                    "transactionid": "AZM-SPO-1",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        transaction_record.refresh_from_db()
        self.assertEqual(transaction_record.status, "success")
        self.assertEqual(transaction_record.transaction_id, "AZM-SPO-1")

    def test_callback_rejects_sponsorship_amount_mismatch(self):
        sponsorship = self.make_sponsorship()
        sponsorship.record_payment(status="initiated")
        response = self.client.post(
            reverse("shop:azampay_callback"),
            data=json.dumps(
                {
                    "utilityref": sponsorship.donation_code,
                    "transactionstatus": "success",
                    "amount": "1",
                    "transactionid": "AZM-SPO-2",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_staff_pauses_and_records_sponsorship_payment(self):
        staff = self.staff_user()
        sponsorship = self.make_sponsorship()
        sponsorship.approve(staff)
        self.client.force_login(staff)
        self.client.post(
            reverse("dashboard:sponsorship_action", kwargs={"pk": sponsorship.pk}),
            {"action": "pause"},
        )
        sponsorship.refresh_from_db()
        self.assertEqual(sponsorship.status, Sponsorship.Status.PAUSED)
        before = sponsorship.transactions.count()
        self.client.post(
            reverse("dashboard:sponsorship_action", kwargs={"pk": sponsorship.pk}),
            {"action": "record-payment", "transaction_id": "REF-SPO-1"},
        )
        self.assertEqual(sponsorship.transactions.count(), before + 1)


class OrderSmsDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="SMS Goats",
            slug="sms-goats",
            category=Product.Category.LIVESTOCK,
            summary="Goats.",
            description="Goats.",
            impact="Impact.",
            image="img/shop/livestock.jpg",
        )
        cls.staff = get_user_model().objects.create_user(
            username="sms.staff", password="TestPass123!", is_staff=True
        )

    def make_order(self, **kwargs):
        data = {
            "product": self.product,
            "full_name": "SMS Buyer",
            "phone": "+255754000123",
            "address": "Dar es Salaam",
            "preferred_date": "2026-12-01",
            "unit_price": 5000,
            "total_price": 5000,
            "payment_method": Order.PaymentMethod.CARD,
        }
        data.update(kwargs)
        return Order.objects.create(**data)

    def test_confirm_payment_reports_sms_success(self):
        order = self.make_order(payment_status=Order.PaymentStatus.PENDING)
        self.client.force_login(self.staff)
        with patch("apps.shop.notifications.send_sms", return_value=True):
            response = self.client.post(
                reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk}),
                follow=True,
            )
        self.assertContains(response, "Order confirmed. SMS sent to the customer.")
        order.refresh_from_db()
        self.assertTrue(order.sms_sent)

    def test_confirm_payment_reports_sms_failure(self):
        order = self.make_order(payment_status=Order.PaymentStatus.PENDING)
        self.client.force_login(self.staff)
        with patch("apps.shop.notifications.send_sms", return_value=False):
            response = self.client.post(
                reverse("dashboard:order_mark_paid", kwargs={"pk": order.pk}),
                follow=True,
            )
        self.assertContains(response, "SMS not sent. Please send the SMS manually.")
        self.assertNotContains(response, "Confirm again")
        order.refresh_from_db()
        self.assertFalse(order.sms_sent)
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)

    def test_send_sms_action_marks_sent(self):
        order = self.make_order(payment_status=Order.PaymentStatus.PAID)
        self.client.force_login(self.staff)
        with patch("apps.shop.notifications.send_sms", return_value=True):
            response = self.client.post(
                reverse("dashboard:order_send_sms", kwargs={"pk": order.pk}),
                follow=True,
            )
        self.assertContains(response, "SMS sent to the customer.")
        order.refresh_from_db()
        self.assertTrue(order.sms_sent)

    def test_send_sms_requires_paid_order(self):
        order = self.make_order(payment_status=Order.PaymentStatus.PENDING)
        self.client.force_login(self.staff)
        with patch("apps.shop.notifications.send_sms", return_value=True) as sms:
            response = self.client.post(
                reverse("dashboard:order_send_sms", kwargs={"pk": order.pk}),
                follow=True,
            )
        self.assertContains(response, "Only paid orders can receive the confirmation SMS.")
        sms.assert_not_called()
        order.refresh_from_db()
        self.assertFalse(order.sms_sent)

    def test_order_list_shows_sms_status_and_button(self):
        not_sent = self.make_order(
            full_name="Not Sent Buyer", payment_status=Order.PaymentStatus.PAID
        )
        sent = self.make_order(
            full_name="Sent Buyer",
            payment_status=Order.PaymentStatus.PAID,
            sms_sent=True,
        )
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:order_list"))
        self.assertNotContains(response, "Send SMS")
        self.assertNotContains(
            response, reverse("dashboard:order_send_sms", kwargs={"pk": not_sent.pk})
        )
        detail = self.client.get(
            reverse("dashboard:order_detail", kwargs={"pk": not_sent.pk})
        )
        self.assertContains(detail, "Send SMS")
        self.assertContains(
            detail, reverse("dashboard:order_send_sms", kwargs={"pk": not_sent.pk})
        )
        sent_detail = self.client.get(
            reverse("dashboard:order_detail", kwargs={"pk": sent.pk})
        )
        self.assertContains(sent_detail, "SMS Sent")
        self.assertNotContains(
            sent_detail, reverse("dashboard:order_send_sms", kwargs={"pk": sent.pk})
        )
