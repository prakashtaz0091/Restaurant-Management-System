from django.urls import path
from .views import *


urlpatterns = [
    path('dashboard/', dashboard_view, name="dashboard"),
    path("menu/", menu_items, name="menu"),
]
