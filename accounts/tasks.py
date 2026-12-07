from django.core.mail import send_mail
from django.conf import settings
from .utils import EmailVerification


def send_verification_email(user, request):
    link = EmailVerification.generate_link(user=user)

    subject = "Verify your email address"

    message = (
        f"Hi {user.username},\n\n"
        f"Please verify your email address by clicking the link below:\n\n"
        f"{link}\n\n"
        f"If you did not request this verification, please ignore this email."
    )

    return send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )