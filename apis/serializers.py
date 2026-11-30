from rest_framework import serializers
from core.models import MenuItem, Table, OrderItem, Order, Reservation
from django.db import transaction
from datetime import datetime
from django.utils import timezone


class MenuItemModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = "__all__"



class OrderItemCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['menuitem', 'quantity']

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        if value > 100:
            raise serializers.ValidationError("Quantity cannot exceed 100.")
        return value

        
class OrderCreateSerializer(serializers.Serializer):
    table = serializers.PrimaryKeyRelatedField(
        queryset=Table.objects.all()
    )
    items = OrderItemCreateSerializer(many=True)

    def validate(self, data):
        if not data.get('items'):
            raise serializers.ValidationError(
                {"items": "Order must have at least one item."}
            )
        return data

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')

        # Calculate each item's total from menuitem price
        for item in items_data:
            item['total'] = item['menuitem'].price * item['quantity']

        order_total = sum(item['total'] for item in items_data)

        order = Order.objects.create(
            table=validated_data['table'],
            total=order_total,
        )

        for item in items_data:            
            OrderItem.objects.create(order=order, **item)
            
        return order
    
    

class OrderModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = "__all__"
        

class ReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ["id", "table", "date", "time", "guests"]
        read_only_fields = ["id"]

    def validate(self, attrs):
        table = attrs["table"]
        reservation_date = attrs["date"]
        reservation_time = attrs["time"]
        guests = attrs["guests"]

        # Check table capacity
        if table.capacity is not None and guests > table.capacity:
            raise serializers.ValidationError({
                "guests": f"This table can accommodate up to {table.capacity} guests."
            })

        # Check for past date/time
        reservation_datetime = datetime.combine(
            reservation_date, reservation_time
        )

        if timezone.is_aware(timezone.now()):
            reservation_datetime = timezone.make_aware(
                reservation_datetime,
                timezone.get_current_timezone()
            )

        if reservation_datetime <= timezone.now():
            raise serializers.ValidationError({
                "date": "You cannot reserve a table for a past date or time."
            })

        # Check for existing reservation on the same table and slot
        conflict = Reservation.objects.filter(
            table=table,
            date=reservation_date,
            time=reservation_time,
        ).exclude(
            status=Reservation.Status.CANCELLED
        ).exists()

        if conflict:
            raise serializers.ValidationError({
                "time": "This table is already reserved for this date and time."
            })

        return attrs 

    
        
    