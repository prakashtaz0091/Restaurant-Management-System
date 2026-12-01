from django.db import models
import uuid
from django.conf import settings
from django.utils import timezone


class MenuItem(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(decimal_places=2, max_digits=10)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to="menu-items/", null=True)
    is_popular = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name
    

class Table(models.Model):
    name = models.CharField(max_length=20, unique=True)
    capacity = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return self.name


class Order(models.Model):
    class StatusChoice(models.TextChoices):
        PREPARING = 'p', 'Preparing'
        READY = 'r', 'Ready'
        SERVED = 's', 'Served'
    
    table = models.ForeignKey(Table, on_delete=models.PROTECT)
    total = models.DecimalField(decimal_places=2, max_digits=10)
    status = models.CharField(max_length=1, choices=StatusChoice, default=StatusChoice.PREPARING)
    
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    
    def __str__(self):
        return f"{self.table} - {self.status}"
    
    
class OrderItem(models.Model):
    menuitem = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.IntegerField(default=1)
    total = models.DecimalField(decimal_places=2, max_digits=10)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, related_name="order_items")
    
    def __str__(self):
        return f"{self.menuitem} x {self.quantity} = {self.total}"
    

class Payment(models.Model):
    class STATUS(models.TextChoices):
        COMPLETE = 'c', 'Complete'
        PENDING = 'p', 'Pending'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    amount = models.IntegerField(default=0, help_text="(in paisa)")
    order = models.OneToOneField(Order, on_delete=models.PROTECT, related_name="payment")
    status = models.CharField(max_length=1, choices=STATUS, default=STATUS.PENDING)
    
    #khalti_fields
    pidx = models.CharField(max_length=200, null=True, unique=True)
    
    def __str__(self):
        return self.id
    
    
class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
        null=True
    )
    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    date = models.DateField()
    time = models.TimeField()
    guests = models.PositiveIntegerField(default=1)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]

    def __str__(self):
        return f"{self.table} - {self.date} {self.time}"
    
    
class APIKey(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    label = models.CharField(max_length=255)

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    allowed_domains = models.TextField(
        blank=True,
        null=True,
        help_text="Comma-separated allowed domains. Example: example.com, app.example.com",
    )

    allowed_ips = models.TextField(
        blank=True,
        null=True,
        help_text="Comma-separated allowed IP addresses. Example: 127.0.0.1, 10.0.0.1",
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return self.expires_at is not None and timezone.now() >= self.expires_at

    def get_allowed_domains(self):
        return [
            domain.strip().lower()
            for domain in self.allowed_domains.split(",")
            if domain.strip()
        ]

    def get_allowed_ips(self):
        return [
            ip.strip()
            for ip in self.allowed_ips.split(",")
            if ip.strip()
        ]

    def __str__(self):
        return self.label
    
    