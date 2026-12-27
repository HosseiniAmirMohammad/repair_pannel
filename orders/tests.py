from unittest.mock import patch

from django.http import Http404
from django.test import RequestFactory, TestCase
from django.urls import reverse

from accounts.models import RepairShop, User
from orders.models import Order


class OrderShopIsolationTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.shop_a = RepairShop.objects.create(name="تعمیرگاه الف")
        self.shop_b = RepairShop.objects.create(name="تعمیرگاه ب")
        self.user_a = User.objects.create_user(
            username="shop-a", password="test12345", shop=self.shop_a
        )
        self.user_b = User.objects.create_user(
            username="shop-b", password="test12345", shop=self.shop_b
        )
        self.order_a = Order.objects.create(
            shop=self.shop_a,
            customer_name="مشتری الف",
            phone="09120000001",
            device="آیفون 15",
            problem="صفحه نمایش شکسته",
            status=Order.Status.PENDING,
        )
        self.order_b = Order.objects.create(
            shop=self.shop_b,
            customer_name="مشتری ب",
            phone="09120000002",
            device="سامسونگ گلکسی S24",
            problem="مشکل باتری",
            status=Order.Status.REPAIRING,
        )
        self.user_without_shop = User.objects.create_user(
            username="no-shop", password="test12345", shop=None
        )

    def test_list_is_limited_to_user_shop(self):
        request = self.factory.get(reverse("order_list"))
        request.user = self.user_a
        with patch("orders.views.render") as mock_render:
            mock_render.return_value = "rendered"
            from orders.views import order_list

            order_list(request)
        context = mock_render.call_args.args[2]
        order_names = list(context["orders"].values_list("customer_name", flat=True))
        self.assertIn("مشتری الف", order_names)
        self.assertNotIn("مشتری ب", order_names)

    def test_search_is_limited_to_user_shop(self):
        request = self.factory.get(reverse("order_list"), {"q": "مشتری ب"})
        request.user = self.user_a
        with patch("orders.views.render") as mock_render:
            mock_render.return_value = "rendered"
            from orders.views import order_list

            order_list(request)
        context = mock_render.call_args.args[2]
        self.assertFalse(context["orders"].exists())

    def test_detail_returns_404_for_another_shop(self):
        request = self.factory.get(
            reverse("order_detail", kwargs={"pk": self.order_b.pk})
        )
        request.user = self.user_a
        from orders.views import order_detail

        with self.assertRaises(Http404):
            order_detail(request, pk=self.order_b.pk)

    def test_status_change_is_limited_to_user_shop(self):
        request = self.factory.post(
            reverse("order_detail", kwargs={"pk": self.order_a.pk}),
            {"status": Order.Status.COMPLETED},
        )
        request.user = self.user_a
        from orders.views import order_detail

        with patch("orders.views.messages.success"):
            order_detail(request, pk=self.order_a.pk)
        self.order_a.refresh_from_db()
        self.order_b.refresh_from_db()
        self.assertEqual(self.order_a.status, Order.Status.COMPLETED)
        self.assertEqual(self.order_b.status, Order.Status.REPAIRING)

    def test_cannot_change_another_shop_status(self):
        request = self.factory.post(
            reverse("order_detail", kwargs={"pk": self.order_b.pk}),
            {"status": Order.Status.COMPLETED},
        )
        request.user = self.user_a
        from orders.views import order_detail

        with self.assertRaises(Http404):
            order_detail(request, pk=self.order_b.pk)


class OrderSearchAndValidationTests(TestCase):
    def setUp(self):
        self.shop_a = RepairShop.objects.create(name="تعمیرگاه الف")
        self.shop_b = RepairShop.objects.create(name="تعمیرگاه ب")
        self.user_a = User.objects.create_user(
            username="shop-a", password="test12345", shop=self.shop_a
        )
        self.order_a = Order.objects.create(
            shop=self.shop_a,
            customer_name="علي كیانی",
            phone="۰۹۱۲٥٠٠٠١٢٣",
            device="آیفون 15",
            problem="صفحه نمایش شکسته",
            status=Order.Status.PENDING,
        )
        self.order_b = Order.objects.create(
            shop=self.shop_b,
            customer_name="علي كیانی",
            phone="09120000099",
            device="سامسونگ گلکسی S24",
            problem="مشکل باتری",
            status=Order.Status.REPAIRING,
        )
        self.user_without_shop = User.objects.create_user(
            username="no-shop", password="test12345", shop=None
        )

    def test_persian_arabic_and_ascii_digits_search_the_same_data(self):
        self.client.force_login(self.user_a)
        for query in ("0912", "۰۹۱۲", "٠٩١٢"):
            with self.subTest(query=query):
                response = self.client.get(reverse("order_list"), {"q": query})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "علي")

    def test_persian_and_arabic_character_variants_search_the_same_data(self):
        self.client.force_login(self.user_a)
        for query in ("علی کیانی", "علي كياني", "علي كیاني"):
            with self.subTest(query=query):
                response = self.client.get(reverse("order_list"), {"q": query})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "علي")

    def test_status_filter_is_kept_with_search(self):
        self.client.force_login(self.user_a)
        response = self.client.get(
            reverse("order_list"),
            {"q": "۰۹۱۲", "status": Order.Status.PENDING},
        )
        self.assertContains(response, "علي")
        self.assertNotContains(response, "سامسونگ گلکسی S24")

    def test_user_without_shop_sees_no_orders(self):
        self.client.force_login(self.user_without_shop)
        response = self.client.get(reverse("order_list"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["orders"].exists())

    def test_user_without_shop_cannot_view_or_change_order(self):
        self.client.force_login(self.user_without_shop)
        detail_url = reverse("order_detail", kwargs={"pk": self.order_a.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 404)
        response = self.client.post(detail_url, {"status": Order.Status.COMPLETED})
        self.assertEqual(response.status_code, 404)

    def test_invalid_status_returns_400_and_does_not_change_order(self):
        self.client.force_login(self.user_a)
        detail_url = reverse("order_detail", kwargs={"pk": self.order_a.pk})
        response = self.client.post(detail_url, {"status": "invalid"})
        self.assertEqual(response.status_code, 400)
        self.assertContains(
            response,
            "وضعیت انتخاب‌شده معتبر نیست.",
            status_code=400,
        )
        self.order_a.refresh_from_db()
        self.assertEqual(self.order_a.status, Order.Status.PENDING)

    def test_list_search_detail_and_change_are_shop_isolated(self):
        self.client.force_login(self.user_a)

        list_response = self.client.get(reverse("order_list"))
        list_orders = list(list_response.context["orders"])
        self.assertIn(self.order_a, list_orders)
        self.assertNotIn(self.order_b, list_orders)

        search_response = self.client.get(
            reverse("order_list"), {"q": "09120000099"}
        )
        self.assertFalse(search_response.context["orders"].exists())

        detail_url = reverse("order_detail", kwargs={"pk": self.order_b.pk})
        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(
            self.client.post(detail_url, {"status": Order.Status.COMPLETED}).status_code,
            404,
        )

        own_detail_url = reverse("order_detail", kwargs={"pk": self.order_a.pk})
        self.assertEqual(
            self.client.post(own_detail_url, {"status": Order.Status.COMPLETED}).status_code,
            302,
        )
