from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from accounts.utils import is_staff


@login_required
@user_passes_test(is_staff)
def dashboard_view(request):
    return render(request, "staff/dashboard.html")
