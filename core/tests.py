from datetime import timedelta
import uuid

from django.test import TestCase
from django.utils import timezone
from django.contrib.auth import get_user_model

from .models import (
    MenuItem,
    Table,
    Order,
    OrderItem,
    Payment,
    Reservation,
    APIKey,
)


User = get_user_model()


class MenuItemTest(TestCase):
    def test_create_menu_item(self):
        item = MenuItem.objects.create(
            name="Pizza",
            price=500.00,
            description="Cheese pizza",
            is_popular=True,
        )

        self.assertEqual(item.name, "Pizza")
        self.assertEqual(item.price, 500.00)
        self.assertTrue(item.is_popular)
        self.assertEqual(str(item), "Pizza")


class TableTest(TestCase):
    def test_create_table(self):
        table = Table.objects.create(name="T1", capacity=4)

        self.assertEqual(table.name, "T1")
        self.assertEqual(table.capacity, 4)
        self.assertEqual(str(table), "T1")

    def test_table_name_is_unique(self):
        Table.objects.create(name="T1")

        with self.assertRaises(Exception):
            Table.objects.create(name="T1")


class OrderTest(TestCase):
    def setUp(self):
        self.table = Table.objects.create(name="T1", capacity=4)

    def test_create_order_with_default_status(self):
        order = Order.objects.create(
            table=self.table,
            total=1000,
        )

        self.assertEqual(order.status, Order.StatusChoice.PREPARING)
        self.assertEqual(order.table, self.table)
        self.assertEqual(str(order), f"{self.table} - p")

    def test_order_status_choices(self):
        self.assertEqual(Order.StatusChoice.PREPARING, "p")
        self.assertEqual(Order.StatusChoice.READY, "r")
        self.assertEqual(Order.StatusChoice.SERVED, "s")


class OrderItemTest(TestCase):
    def setUp(self):
        self.table = Table.objects.create(name="T1")
        self.order = Order.objects.create(
            table=self.table,
            total=500,
        )
        self.menu_item = MenuItem.objects.create(
            name="Burger",
            price=250,
        )

    def test_create_order_item(self):
        item = OrderItem.objects.create(
            menuitem=self.menu_item,
            quantity=2,
            total=500,
            order=self.order,
        )

        self.assertEqual(item.menuitem, self.menu_item)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.order, self.order)
        self.assertEqual(str(item), "Burger x 2 = 500")


class PaymentTest(TestCase):
    def setUp(self):
        self.table = Table.objects.create(name="T1")
        self.order = Order.objects.create(
            table=self.table,
            total=500,
        )

    def test_create_payment(self):
        payment = Payment.objects.create(
            order=self.order,
            amount=50000,
        )

        self.assertIsInstance(payment.id, uuid.UUID)
        self.assertEqual(payment.amount, 50000)
        self.assertEqual(payment.status, Payment.STATUS.PENDING)
        self.assertEqual(payment.order, self.order)

    def test_payment_order_is_one_to_one(self):
        Payment.objects.create(
            order=self.order,
            amount=50000,
        )

        with self.assertRaises(Exception):
            Payment.objects.create(
                order=self.order,
                amount=50000,
            )


class ReservationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword",
        )
        self.table = Table.objects.create(name="T1", capacity=4)

    def test_create_reservation(self):
        reservation = Reservation.objects.create(
            user=self.user,
            table=self.table,
            date="2026-12-01",
            time="18:00",
            guests=3,
        )

        self.assertEqual(reservation.user, self.user)
        self.assertEqual(reservation.table, self.table)
        self.assertEqual(reservation.guests, 3)
        self.assertEqual(reservation.status, Reservation.Status.PENDING)

    def test_reservation_ordering(self):
        later = Reservation.objects.create(
            user=self.user,
            table=self.table,
            date="2026-12-02",
            time="19:00",
        )
        earlier = Reservation.objects.create(
            user=self.user,
            table=self.table,
            date="2026-12-01",
            time="18:00",
        )

        reservations = list(Reservation.objects.all())

        self.assertEqual(reservations[0], earlier)
        self.assertEqual(reservations[1], later)


class APIKeyTest(TestCase):
    def test_create_api_key(self):
        api_key = APIKey.objects.create(label="Frontend API")

        self.assertIsInstance(api_key.id, uuid.UUID)
        self.assertTrue(api_key.is_active)
        self.assertIsNone(api_key.expires_at)
        self.assertEqual(str(api_key), "Frontend API")

    def test_api_key_not_expired(self):
        api_key = APIKey.objects.create(label="Valid Key")

        self.assertFalse(api_key.is_expired())

    def test_api_key_expired(self):
        api_key = APIKey.objects.create(
            label="Expired Key",
            expires_at=timezone.now() - timedelta(days=1),
        )

        self.assertTrue(api_key.is_expired())

    def test_api_key_expiry_in_future(self):
        api_key = APIKey.objects.create(
            label="Future Key",
            expires_at=timezone.now() + timedelta(days=1),
        )

        self.assertFalse(api_key.is_expired())

    def test_get_allowed_domains(self):
        api_key = APIKey.objects.create(
            label="Domain Key",
            allowed_domains=" example.com, app.example.com , ",
        )

        self.assertEqual(
            api_key.get_allowed_domains(),
            ["example.com", "app.example.com"],
        )

    def test_get_allowed_ips(self):
        api_key = APIKey.objects.create(
            label="IP Key",
            allowed_ips="127.0.0.1, 10.0.0.1 , ",
        )

        self.assertEqual(
            api_key.get_allowed_ips(),
            ["127.0.0.1", "10.0.0.1"],
        )