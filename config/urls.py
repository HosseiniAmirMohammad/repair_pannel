from django.contrib import admin
from django.urls import include, path

from orders import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", views.order_list, name="order_list"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
]

admin.site.site_header = "مدیریت تعمیرگاه"
admin.site.site_title = "پنل مدیریت"
admin.site.index_title = "داشبورد"
