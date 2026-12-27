from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import F, Q, Value
from django.db.models.functions import Replace
from django.shortcuts import get_object_or_404, redirect, render

from .models import Order


PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ASCII_DIGITS = "0123456789"


def normalize_search_text(value):
    normalized = str(value).strip()
    normalized = normalized.translate(str.maketrans(PERSIAN_DIGITS, ASCII_DIGITS))
    normalized = normalized.translate(str.maketrans(ARABIC_DIGITS, ASCII_DIGITS))
    normalized = normalized.translate(str.maketrans({"ي": "ی", "ك": "ک"}))
    return normalized


def normalize_order_search_fields(orders):
    replacements = list(zip(PERSIAN_DIGITS, ASCII_DIGITS))
    replacements += list(zip(ARABIC_DIGITS, ASCII_DIGITS))
    replacements += [("ي", "ی"), ("ك", "ک")]

    normalized_fields = {}
    for field in ("customer_name", "phone", "device"):
        expression = F(field)
        for old, new in replacements:
            expression = Replace(expression, Value(old), Value(new))
        normalized_fields[f"_normalized_{field}"] = expression
    return orders.annotate(**normalized_fields)


@login_required
def order_list(request):
    orders = Order.objects.for_user(request.user)
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    orders = normalize_order_search_fields(orders)
    if q:
        q = normalize_search_text(q)
        orders = orders.filter(
            Q(_normalized_customer_name__icontains=q)
            | Q(_normalized_phone__icontains=q)
            | Q(_normalized_device__icontains=q)
        )
    if status:
        orders = orders.filter(status=status)
    return render(
        request,
        "orders/list.html",
        {
            "orders": orders,
            "q": q,
            "status": status,
            "statuses": Order.Status.choices,
        },
    )


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.for_user(request.user), pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in Order.Status.values:
            order.status = new_status
            order.save(update_fields=["status", "updated_at"])
            messages.success(request, "وضعیت سفارش با موفقیت ذخیره شد.")
            return redirect("order_detail", pk=order.pk)
        return render(
            request,
            "orders/detail.html",
            {
                "order": order,
                "statuses": Order.Status.choices,
                "status_error": "وضعیت انتخاب‌شده معتبر نیست.",
            },
            status=400,
        )
    return render(
        request,
        "orders/detail.html",
        {
            "order": order,
            "statuses": Order.Status.choices,
        },
    )
