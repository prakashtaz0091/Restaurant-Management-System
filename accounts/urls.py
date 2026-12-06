from django.urls import path
from .views import *

urlpatterns = [
    path("login/", login_view, name="login-page" ),
    path("logout/", logout_view, name="logout-page" ),
    path("signup/", signup_view, name="signup-page" ),
    path('profile/', profile_view, name='profile-page'),
    
    path('verify/email/initiate/', verify_email_initiate, name="verify-email-initiate"),
    path('verify/email/<token>/', verify_email, name="verify-email"),
]