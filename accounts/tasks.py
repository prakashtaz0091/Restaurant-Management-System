# services.py

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from .utils import EmailVerification

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


def send_verification_email(user, request):
    link = EmailVerification.generate_link(user=user)

    context = {
        "user": user,
        "verification_url": link,
    }

    html_content = render_to_string(
        "emails/verify_email.html",
        context,
    )

    text_content = (
        f"Hi {user.username},\n\n"
        f"Verify your email: {link}"
    )

    email = EmailMultiAlternatives(
        subject="Verify your email address",
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email, "code.ing2468@gmail.com"],
    )
    print(user.email, link)

    email.attach_alternative(html_content, "text/html")
    
    

    return email.send(fail_silently=False)