from .models import Profile


def navigation_context(request):
    if not request.user.is_authenticated:
        return {"role_label": "", "role_code": "", "is_admin": False}
    if request.user.is_superuser:
        return {"role_label": "Administrator", "role_code": Profile.Role.ADMIN, "is_admin": True}
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return {
        "role_label": profile.get_role_display(),
        "role_code": profile.role,
        "is_admin": profile.role == Profile.Role.ADMIN,
    }
