
from django.conf import settings
from django.core import signing
from django.urls import reverse


class EmailVerification:
    SALT = settings.SALT
    DEFAULT_EXPIRY = settings.EMAIL_VERIFICATION_EXPIRY_TIME

    @classmethod
    def generate_link(cls, user):
        """Generate an email verification link."""

        payload = {
            "user_id": user.pk,
            "email": user.email,
        }

        token = signing.dumps(
            payload,
            salt=cls.SALT,
        )

        path = reverse(
            "verify-email",
            kwargs={"token": token},
        )

        return f"{settings.FRONTEND_URL}{path}"

    @classmethod
    def verify_token(cls, token, max_age=None):
        """Validate token and check expiration."""

        try:
            return signing.loads(
                token,
                salt=cls.SALT,
                max_age=max_age or cls.DEFAULT_EXPIRY,
            )

        except (signing.SignatureExpired, signing.BadSignature):
            return None


def is_staff(user):
    return user.is_staff