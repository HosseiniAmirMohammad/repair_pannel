from django.db import models
from accounts.models import RepairShop


class OrderSet(models.QuerySet):
    def for_user(self, user):
        if not user.shop_id:
            return self.none()
        return self.filter(shop_id=user.shop_id)


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار"
        REPAIRING = "repairing", "در حال تعمیر"
        COMPLETED = "completed", "انجام شده"
        CANCELED = "canceled", "لغو شده"
        READY = "ready", "آماده شده"
        DELIVERED = "delivered", "تحویل داده شده"
        RECEIVED = "received", "دریافت‌شده"

    shop = models.ForeignKey(
        RepairShop,
        verbose_name="تعمیرگاه",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    customer_name = models.CharField("نام مشتری", max_length=100)
    phone = models.CharField("شماره موبایل", max_length=11)
    device = models.CharField("مدل گوشی", max_length=100)
    problem = models.TextField("دلیل خرابی")
    status = models.CharField(
        "وضعیت", max_length=20, choices=Status.choices, default=Status.RECEIVED
    )
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین تغییر", auto_now=True)
    objects = OrderSet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

    def __str__(self):
        return f"{self.customer_name} - {self.device}"
