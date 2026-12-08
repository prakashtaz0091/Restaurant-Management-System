from datetime import timedelta

from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from core.models import APIKey, MenuItem, Order, OrderItem, Payment, Reservation, Table


def get_dashboard_metrics():
    """Everything the admin dashboard partial needs, in one dict."""
    now = timezone.now()
    today = timezone.localdate()
    week_start = today - timedelta(days=6)  # last 7 days including today

    # ---- Today's orders ----
    t = Order.objects.filter(created_at__date=today).aggregate(count=Count("id"), sales=Sum("total"))
    orders_today = t["count"] or 0
    sales_today = t["sales"] or 0
    avg_order_today = (sales_today / orders_today) if orders_today else 0

    # ---- Live kitchen status (all open orders, not just today's) ----
    open_orders = dict(
        Order.objects.exclude(status=Order.StatusChoice.SERVED)
        .values_list("status")
        .annotate(c=Count("id"))
    )
    preparing = open_orders.get(Order.StatusChoice.PREPARING, 0)
    ready = open_orders.get(Order.StatusChoice.READY, 0)

    # ---- Tables ----
    tables_total = Table.objects.count()
    tables_in_use = (
        Order.objects.exclude(status=Order.StatusChoice.SERVED).values("table").distinct().count()
    )

    # ---- Payments (Payment.amount is in paisa -> convert to rupees) ----
    pending = Payment.objects.filter(status=Payment.STATUS.PENDING).aggregate(
        count=Count("id"), amount=Sum("amount")
    )
    collected_today = (
        Payment.objects.filter(status=Payment.STATUS.COMPLETE, order__created_at__date=today)
        .aggregate(amount=Sum("amount"))["amount"]
        or 0
    )

    # ---- Last 7 days: sales per day + top items ----
    daily = {
        row["day"]: row["sales"]
        for row in Order.objects.filter(created_at__date__gte=week_start)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(sales=Sum("total"))
    }
    days = []
    for i in range(7):
        d = week_start + timedelta(days=i)
        days.append({"date": d, "sales": daily.get(d, 0)})
    peak = max((d["sales"] for d in days), default=0)
    for d in days:
        d["pct"] = int(d["sales"] / peak * 100) if peak else 0

    top_items = list(
        OrderItem.objects.filter(order__created_at__date__gte=week_start)
        .values("menuitem__name")
        .annotate(qty=Sum("quantity"))
        .order_by("-qty")[:5]
    )

    # ---- Reservations ----
    res_today = Reservation.objects.filter(date=today)
    reservations = {
        "today": res_today.count(),
        "today_confirmed": res_today.filter(status=Reservation.Status.CONFIRMED).count(),
        "pending": Reservation.objects.filter(
            date__gte=today, status=Reservation.Status.PENDING
        ).count(),
    }

    # ---- Menu ----
    menu = {
        "total": MenuItem.objects.count(),
        "popular": MenuItem.objects.filter(is_popular=True).count(),
        "no_image": MenuItem.objects.filter(Q(image__isnull=True) | Q(image="")).count(),
    }

    # ---- API keys ----
    usable = APIKey.objects.filter(is_active=True).filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=now)
    )
    api_keys = {
        "active": usable.count(),
        "expiring_soon": usable.filter(expires_at__lte=now + timedelta(days=7)).count(),
        "expired": APIKey.objects.filter(expires_at__lte=now).count(),
    }

    return {
        "orders_today": orders_today,
        "sales_today": sales_today,
        "avg_order_today": avg_order_today,
        "collected_today": collected_today / 100,
        "preparing": preparing,
        "ready": ready,
        "tables_total": tables_total,
        "tables_in_use": tables_in_use,
        "pending_payments": pending["count"] or 0,
        "pending_payments_amount": (pending["amount"] or 0) / 100,
        "days": days,
        "week_sales": sum(d["sales"] for d in days),
        "top_items": top_items,
        "reservations": reservations,
        "menu": menu,
        "api_keys": api_keys,
    }

def _filters(request):
    """Return the cleaned (status, table) filters from the query string."""
    status = request.GET.get("status", "")
    if status not in [value for value, _ in Order.StatusChoice.choices]:
        status = ""
    table = request.GET.get("table", "")
    if not table.isdigit():
        table = ""
    return status, table