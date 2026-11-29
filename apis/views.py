from rest_framework import viewsets, views, status
from core.models import MenuItem
from .serializers import (
                        MenuItemModelSerializer,
                        OrderCreateSerializer,
                        OrderModelSerializer,
                        ReservationCreateSerializer,
                    )
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .permissions import HasValidAPIKey
from .throttles import APIKeyRateThrottle



class MenuItemModelViewset(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemModelSerializer
    
    
class OrderCreateAPIView(views.APIView):
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if serializer.is_valid():
            order = serializer.save()
            return Response(OrderModelSerializer(order).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)   
    
    
class TableReserveAPIView(views.APIView):
    permission_classes = [HasValidAPIKey]
    throttle_classes = [APIKeyRateThrottle]

    def post(self, request):
        serializer = ReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reservation = serializer.save(user=request.user)

        return Response(
            {
                "message": "Reservation created successfully.",
                "reservation": ReservationCreateSerializer(reservation).data,
            },
            status=status.HTTP_201_CREATED,
        )