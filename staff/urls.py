from django.urls import path
from .views import *


urlpatterns = [
    path('dashboard/', dashboard_view, name="dashboard"),
    path("menu/", menu_items, name="menu"),
    path("orders/", orders, name="orders"),
    path("orders/<int:pk>/status/", update_order_status, name="order-status"),
    path("table-qrs/", table_qrs, name="table-qrs"),
]
