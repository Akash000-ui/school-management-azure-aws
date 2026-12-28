from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from .forms import StudentRegistrationForm
from .models import Profile


def get_profile(user):
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={
            "role": Profile.Role.ADMIN if user.is_superuser else Profile.Role.STUDENT,
            "is_approved": user.is_superuser,
        },
    )
    return profile


def _role_for(user):
    if user.is_superuser:
        return "ADMIN"
    return get_profile(user).role


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            if _role_for(request.user) not in roles:
                messages.error(request, "You do not have permission to view that page.")
                return redirect("school:dashboard")
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator


def login_view(request):
    if request.user.is_authenticated:
        return redirect("school:dashboard")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is None:
            messages.error(request, "We could not match that username and password.")
        elif _role_for(user) == "STUDENT" and not get_profile(user).is_approved:
            login(request, user)
            return redirect("accounts:pending")
        else:
            login(request, user)
            return redirect("school:dashboard")
    return render(request, "accounts/login.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("school:dashboard")
    form = StudentRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Registration submitted. An administrator must approve your account before login.")
        return redirect("accounts:login")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def pending(request):
    if request.user.is_superuser or get_profile(request.user).is_approved:
        return redirect("school:dashboard")
    return render(request, "accounts/pending.html")


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been signed out safely.")
    return redirect("accounts:login")

# Create your views here.
