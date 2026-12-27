from django.db import models
from django.contrib.auth.models import AbstractUser


class RepairShop(models.Model):
    name = models.CharField("نام تعمیرگاه", max_length=100)

    def __str__(self):
        return self.name


class User(AbstractUser):
    shop = models.ForeignKey(
        RepairShop,
        verbose_name="تعمیرگاه",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="users",
    )
