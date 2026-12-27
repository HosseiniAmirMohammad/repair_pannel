from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import RepairShop, User

admin.site.register(RepairShop)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("تعمیرگاه", {"fields": ("shop",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("تعمیرگاه", {"fields": ("shop",)}),)
