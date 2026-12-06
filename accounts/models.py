from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()   

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    is_email_verified = models.BooleanField(default=False)