import os

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import RepairShop, User
from orders.models import Order

DATA = {
    "tehranpars": (
        "تعمیرگاه موبایل تهران پارس",
        ["رضا خسروی", "نیما موسوی", "کاوه حسینی", "پیمان محمدی"],
    ),
    "shiraz": (
        "تعمیرگاه موبایل شیراز",
        ["علی رضایی", "محمدرضا کریمی", "حسین مهدیان", "عرفان پاکبان"],
    ),
}
DEVICES = [
    "آیفون 15",
    "سامسونگ گلکسی S24",
    "شیائومی 14",
    "سامسونگ گلکسی A55",
    "هوآوی P60",
    "گوگل پیکسل 8",
]
PROBLEMS = [
    "صفحه نمایش شکسته",
    "مشکل باتری",
    "مشکل شارژ",
    "مشکل نرم‌افزار",
]

STATUS = [
    Order.Status.PENDING,
    Order.Status.REPAIRING,
    Order.Status.COMPLETED,
    Order.Status.CANCELED,
    Order.Status.READY,
    Order.Status.DELIVERED,
    Order.Status.RECEIVED,
]


class Command(BaseCommand):
    help = "ایجاد داده‌های نمونه برای تست"

    def handle(self, *args, **options):
        with transaction.atomic():
            start = 0
            for username, (shop_name, customers) in DATA.items():
                shop, _ = RepairShop.objects.get_or_create(name=shop_name)

                if not User.objects.filter(username=username).exists():
                    User.objects.create_user(
                        username=username, password="test12345", shop=shop
                    )

                if shop.orders.exists():
                    continue

                orders = [
                    Order(
                        shop=shop,
                        customer_name=name,
                        phone=f"0912000{idx:04d}",
                        device=DEVICES[idx % len(DEVICES)],
                        problem=PROBLEMS[idx % len(PROBLEMS)],
                        status=STATUS[idx % len(STATUS)],
                    )
                    for idx, name in enumerate(customers, start)
                ]
                Order.objects.bulk_create(orders)
                start += len(customers)

        self.stdout.write(self.style.SUCCESS("DATA SUCCESSFULLY CREATED"))
