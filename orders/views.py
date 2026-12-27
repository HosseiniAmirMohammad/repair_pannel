from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Order


@login_required
def order_list(request):
    orders = Order.objects.for_user(request.user)
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if q:
        orders = orders.filter(
            Q(customer_name__icontains=q) | Q(phone__icontains=q) | Q(car__icontains=q)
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
        return redirect("order_detail", pk=order.pk)
    return render(
        request,
        "orders/detail.html",
        {
            "order": order,
            "statuses": Order.Status.choices,
        },
    )
