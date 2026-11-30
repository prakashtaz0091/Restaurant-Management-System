from urllib.parse import urlparse
from ipaddress import ip_address

from rest_framework.permissions import BasePermission

from core.models import APIKey
from django.core.exceptions import ValidationError


class HasValidAPIKey(BasePermission):
    message = "Invalid or unauthorized API key."

    def has_permission(self, request, view):
        key = request.headers.get("X-API-Key")

        if not key:
            print("No api key")
            return False

        try:
            api_key = APIKey.objects.get(pk=key, is_active=True)
        except ValidationError:
            print("Invalid key format")
            return False
        except (APIKey.DoesNotExist, ValueError, TypeError):
            return False

        # Expiry check
        if api_key.is_expired():
            print("API key expired")
            return False

        # IP restriction
        allowed_ips = api_key.get_allowed_ips()

        if allowed_ips:
            request_ip = request.META.get("REMOTE_ADDR")
            print("clients IP")
            if request_ip not in allowed_ips:
                return False

        # Domain restriction
        allowed_domains = api_key.get_allowed_domains()

        if allowed_domains:
            origin = request.headers.get("Origin")

            print("clients origin ", origin)
            if not origin:
                return False

            origin_host = urlparse(origin).hostname

            if not origin_host:
                return False

            origin_host = origin_host.lower()

            if origin_host not in allowed_domains:
                return False

        # Store key on request in case the view needs it
        request.api_key = api_key

        return True