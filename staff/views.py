from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required, user_passes_test
from accounts.utils import is_staff
from .forms import MenuItemForm
from core.models import MenuItem




@login_required
@user_passes_test(is_staff)
def dashboard_view(request):
    return render(request, "staff/dashboard.html")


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