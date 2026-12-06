from django.shortcuts import render, redirect, get_object_or_404
from .forms import SignupForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.views.decorators.http import require_POST, require_GET
from .utils import EmailVerification
from django.contrib.auth import get_user_model
from .tasks import send_verification_email

User = get_user_model()   


@require_GET
def verify_email(request, token):
    result = EmailVerification.verify_token(token=token)
    print(result)
    if result is None:
        messages.error(request, "Email verification failed, please re-try")
    elif request.user.is_authenticated:
        if request.user.email == result.get('email') and request.user.id == result.get('user_id'):
            request.user.profile.is_email_verified = True
            request.user.profile.save()
            messages.success(request, "Email verified")
        else:
            messages.error(request, "Email verification failed, please re-try")
    else:
        user = get_object_or_404(User, email=result.get('email'))
        user.profile.is_email_verified = True
        user.profile.save()
        messages.success(request, "Email verified")
        
        
    return redirect("profile-page")

@require_POST
def verify_email_initiate(request):
    result = send_verification_email(request=request, user=request.user)
    messages.success(request, "Verification link has been sent to your email")
    return redirect("profile-page")
        

@login_required
def profile_view(request):

    password_form = PasswordChangeForm(request.user)

    if request.method == "POST":
        password_form = PasswordChangeForm(
            request.user,
            request.POST
        )

        if password_form.is_valid():
            user = password_form.save()

            # Keep user logged in after password change
            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Your password has been changed successfully."
            )

            return redirect('profile-page')

        messages.error(
            request,
            "Please correct the errors below."
        )

    context = {
        'profile_user': request.user,
        'password_form': password_form,
    }

    return render(request, 'accounts/profile.html', context)


def logout_view(request):
    logout(request)
    return redirect("login-page")


def login_view(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(username=email, password=password)
        if user is None:
            messages.error(request, "Invalid credentials")
            return redirect("login-page")
        
        login(request, user)
        messages.success(request, "Welcome to YAKHotel")
        return redirect("home-page")            
        
    return render(request, "accounts/login.html")


def signup_view(request):
    if request.method == "POST":
        sign_form = SignupForm(request.POST)
        
        if not sign_form.is_valid():
            return render(request, "accounts/signup.html", {
                'form':sign_form
            })
        
        # user registration
        user = User.objects.create_user(
            username=sign_form.cleaned_data.get('email'),
            email=sign_form.cleaned_data.get('email'),
            password=sign_form.cleaned_data.get('password')
        )
        if not user:
            messages.error(request, "Something went wrong, please try again later")
        
        messages.success(request, "Sign up successful, please login now.")
        return redirect("login-page")
        
    
    sign_form = SignupForm()
    return render(request, "accounts/signup.html", {
        'form': sign_form
    })