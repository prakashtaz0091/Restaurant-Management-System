from django.shortcuts import render, redirect
from .models import MenuItem, Order, OrderItem, Payment, Table
import json
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
import requests
from django.urls import reverse   
from django.conf import settings
from django.db import transaction



def home_view(request):
    # ...
    return render(request, "core/home.html")


def about_view(request):
    return render(request, "core/about-us.html")


def menu_view(request, table_id):
    menu_items = MenuItem.objects.all()
    
    request.session["table_id"] = table_id
    
    return render(request, "core/hotel-menu.html", {
        'menu_items':menu_items,
        'table_id': table_id
    })
    
    
def cart_view(request):
    table_id = request.session["table_id"]
    
    return render(request, "core/cart.html", {
        'table_id': table_id
    })


def order_view(request):
    if request.method == "POST":
        menu_cart = json.loads(request.POST.get("menuCart", "[]"))
        table_id = request.POST.get("table_id")

        # Extract menu item IDs
        menu_item_ids = [item["id"] for item in menu_cart]

        # Fetch all menu items in a single query
        menu_items = MenuItem.objects.in_bulk(menu_item_ids)

        order_items = []
        order_total = 0

        for item in menu_cart:
            menu_item = menu_items.get(int(item["id"]))

            if menu_item is None:
                continue

            quantity = int(item["quantity"])
            item_total = quantity * menu_item.price

            order_items.append(
                OrderItem(
                    menuitem=menu_item,
                    quantity=quantity,
                    total=item_total,
                )
            )

            order_total += item_total

        with transaction.atomic():
            order = Order.objects.create(
                table_id=table_id,
                total=order_total,
            )

            # Assign order to all order items
            for order_item in order_items:
                order_item.order = order

            OrderItem.objects.bulk_create(order_items)

        order_ids = request.session.get("order_ids", [])
        order_ids.append(order.id)
        request.session["order_ids"] = order_ids

        return JsonResponse({
            "order_id": order.id
        })

    else:
        table_id = request.session.get("table_id")

        tables = Table.objects.all() if table_id is None else Table.objects.none()

        order_ids = request.session.get("order_ids", [])

        orders = (
            Order.objects.filter(id__in=order_ids)
            .order_by("-created_at").prefetch_related("order_items", "order_items__menuitem").select_related("payment")
        )

        return render(request, "core/order-list.html", {
            "table_id": table_id,
            "orders": orders,
            "tables": tables,
        })

def order_status_view(request, order_id):
    order = Order.objects.get(id=order_id)

    return JsonResponse({
        'order_id': order.id,
        'status': order.status,
        'status_display': order.get_status_display()
    })
    

def payment_view(request):
    if request.method == "POST":
        order_id = request.POST.get('order_id')
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            messages.error(request, "Payment initiation failed")
            return redirect("order-page")
        
        payment, created = Payment.objects.get_or_create(
            order = order,
            defaults={
                "amount": order.total*100
            }
        )
        
        url = "https://dev.khalti.com/api/v2/epayment/initiate/"
        return_url = request.build_absolute_uri(reverse('payment_confirm_view'))

        payload = json.dumps({
            "return_url": return_url,
            "website_url": "https://example.com/",
            "amount": str(payment.amount),
            "purchase_order_id": str(payment.id),
            "purchase_order_name": "test",
            "customer_info": {
            "name": "Ram Bahadur",
            "email": "test@khalti.com",
            "phone": "9800000001"
            }
        })
        headers = {
            'Authorization': f'key {settings.KHALTI_SECRET_KEY}',
            'Content-Type': 'application/json',
        }

        response = requests.request("POST", url, headers=headers, data=payload)
        data = response.json()
        payment.pidx = data.get('pidx')
        payment.save()
        
        return redirect(data.get('payment_url'))
        
        
def payment_confirm_view(request):
    url = "https://dev.khalti.com/api/v2/epayment/lookup/"
    payload = json.dumps({
        "pidx": request.GET.get('pidx')
    })
    headers = {
        'Authorization': f'key {settings.KHALTI_SECRET_KEY}',
        'Content-Type': 'application/json',
    }

    response = requests.request("POST", url, headers=headers, data=payload)
    data = response.json()
    amount = data.get('total_amount')
    status = data.get('status')
    pidx = data.get('pidx')
    
    try:
        payment = Payment.objects.get(pidx=pidx)
    except Payment.DoesNotExist:
        messages.error(request, "Payment reference doesn't exist. Please contact administrator")
    else:
        if status == "Completed" and amount == payment.amount:
            payment.status = Payment.STATUS.COMPLETE
            payment.save()
            messages.success(request, "Payment success for order")
        else:
            messages.success(request, "Payment failed")
            
             
    return redirect("order-page")


    
