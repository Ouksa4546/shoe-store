from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from .models import Category, Product, Order

FORM = {
    "full_name": "Jane Doe",
    "email": "jane@example.com",
    "phone": "555-0199",
    "address": "123 Market St",
    "payment_method": Order.PaymentMethod.COD,
}


class EcommerceFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Running", slug="running")
        self.product = Product.objects.create(
            category=self.category, name="AeroRun 2", slug="aerorun-2",
            brand="Stride", price=Decimal("40.00"), stock=2, is_active=True,
        )
        self.sold_out_product = Product.objects.create(
            category=self.category, name="Limited Sneaker", slug="limited-sneaker",
            price=Decimal("15.00"), stock=0, is_active=True,
        )

    def test_pages_load(self):
        for url in [
            reverse("store:product_list"),
            self.category.get_absolute_url(),
            self.product.get_absolute_url(),
            reverse("store:cart_detail"),
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_search_by_brand(self):
        response = self.client.get(reverse("store:product_list"), {"q": "stride"})
        self.assertContains(response, "AeroRun 2")
        self.assertNotContains(response, "Limited Sneaker")

    def test_cannot_add_sold_out_product_to_cart(self):
        response = self.client.post(
            reverse("store:cart_add", args=[self.sold_out_product.id]), {"quantity": 1}
        )
        self.assertRedirects(response, self.sold_out_product.get_absolute_url())
        self.assertEqual(self.client.session.get("cart", {}), {})

    def test_cart_caps_quantity_at_available_stock(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 99})
        cart = self.client.session["cart"]
        self.assertEqual(cart[str(self.product.id)]["quantity"], 2)

    def test_bad_quantity_becomes_one(self):
        for bad in ["-5", "abc", "0"]:
            self.client.post(
                reverse("store:cart_add", args=[self.product.id]),
                {"quantity": bad, "override": "True"},
            )
            self.assertEqual(self.client.session["cart"][str(self.product.id)]["quantity"], 1)

    def test_cart_page_does_not_break_session(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 1})
        self.assertEqual(self.client.get(reverse("store:cart_detail")).status_code, 200)
        self.assertEqual(self.client.get(reverse("store:cart_detail")).status_code, 200)

    def test_remove_from_cart(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 1})
        self.client.post(reverse("store:cart_remove", args=[self.product.id]))
        self.assertEqual(self.client.session["cart"], {})

    def test_empty_cart_redirects_away_from_checkout(self):
        response = self.client.get(reverse("store:checkout"))
        self.assertRedirects(response, reverse("store:product_list"))

    def test_atomic_checkout_deducts_stock_and_snapshots_price(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 2})
        response = self.client.post(reverse("store:checkout"), FORM)

        order = Order.objects.get()
        self.assertRedirects(response, reverse("store:order_success", args=[order.id]))

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 0)
        self.assertEqual(self.client.session.get("cart", {}), {})

        self.product.price = Decimal("55.00")
        self.product.save()
        order_item = order.items.first()
        self.assertEqual(order_item.price, Decimal("40.00"))
        self.assertEqual(order.total_cost, Decimal("80.00"))

    def test_checkout_rolls_back_if_stock_depleted_mid_session(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 2})
        self.product.stock = 1
        self.product.save()

        response = self.client.post(reverse("store:checkout"), FORM)

        self.assertRedirects(response, reverse("store:cart_detail"))
        self.assertEqual(Order.objects.count(), 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)

    def test_inactive_product_hidden_from_store(self):
        self.product.is_active = False
        self.product.save()
        self.assertEqual(self.client.get(self.product.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get(reverse("store:product_list")), "AeroRun 2")
