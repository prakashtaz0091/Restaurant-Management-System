from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from accounts.utils import is_staff
from .forms import MenuItemForm, OrderStatusForm
from core.models import MenuItem, Order, OrderItem, Table
from django.urls import reverse
from django.utils.http import urlencode
from .utils import _filters, get_dashboard_metrics
from django.conf import settings




@login_required
@user_passes_test(is_staff)
def dashboard_view(request):
    metrics_dict = get_dashboard_metrics()
    return render(request, "staff/dashboard.html", {
        'metrics': metrics_dict
    })


def menu_items(request):
    """List menu items and create a new one from the same page."""
    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("menu")
    else:
        form = MenuItemForm()

    items = MenuItem.objects.order_by("name")
    return render(request, "staff/menu.html", {"form": form, "items": items})


def orders(request):
    """One row per order item. Optional ?status=p|r|s and ?table=<id> filters."""
    status, table = _filters(request)
 
    rows = OrderItem.objects.select_related("menuitem", "order", "order__table")
    if status:
        rows = rows.filter(order__status=status)
    if table:
        rows = rows.filter(order__table_id=table)
 
    return render(request, "staff/orders.html", {
        "rows": rows.order_by("-order__created_at", "order_id", "id"),
        "form": OrderStatusForm(),
        "status": status,
        "table": table,
        "status_choices": Order.StatusChoice.choices,
        "tables": Table.objects.all(),
    })
 
 
@require_POST
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    form = OrderStatusForm(request.POST, instance=order)
    if form.is_valid():
        form.save()
 
    # Keep the active filters after saving
    status, table = _filters(request)
    params = {k: v for k, v in (("status", status), ("table", table)) if v}
    url = reverse("orders")
    return redirect(f"{url}?{urlencode(params)}" if params else url)



def table_qrs(request):
    """Prepare one table-selection URL per table, grouped 3 per printed A4 page."""
    cards = [
        {
            "name": str(table),
            # Same host the staff member is using. Swap for reverse(...) if you have a named URL.
            "url": request.build_absolute_uri(f"/hotel-menu/tables/{table.pk}/"),
        }
        for table in Table.objects.all()
    ]
    pages = [cards[i:i + 3] for i in range(0, len(cards), 3)]
 
    return render(request, "staff/table_qrs.html", {
        "pages": pages,
        "count": len(cards),
        "hotel_name": settings.HOTEL_NAME,
        "hotel_contact": settings.HOTEL_CONTACT,
    })
 
