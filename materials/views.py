from django.contrib import messages
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import Profile
from accounts.views import get_profile, role_required
from school.models import SchoolClass

from .forms import StudyMaterialForm
from .models import StudyMaterial


def _role_label(user):
    if user.is_superuser:
        return "Administrator"
    return get_profile(user).get_role_display()


@role_required("ADMIN", "TEACHER", "STUDENT")
def material_list(request):
    profile = get_profile(request.user)
    materials = StudyMaterial.objects.select_related("classroom", "uploaded_by")
    if profile.role == Profile.Role.STUDENT:
        materials = materials.filter(classroom=profile.classroom)
    elif profile.role == Profile.Role.TEACHER:
        materials = materials.filter(classroom__teachers=request.user)
    return render(request, "materials/material_list.html", {
        "materials": materials.distinct(),
        "role_label": _role_label(request.user),
        "is_teacher": profile.role == Profile.Role.TEACHER,
        "is_admin": profile.role == Profile.Role.ADMIN or request.user.is_superuser,
    })


@role_required("ADMIN", "TEACHER")
def material_upload(request):
    profile = get_profile(request.user)
    form = StudyMaterialForm(request.POST or None, request.FILES or None)
    allowed = SchoolClass.objects.all() if profile.role == Profile.Role.ADMIN else SchoolClass.objects.filter(teachers=request.user)
    form.fields["classroom"].queryset = allowed
    if request.method == "POST" and form.is_valid():
        material = form.save(commit=False)
        material.uploaded_by = request.user
        material.save()
        messages.success(request, "Study material uploaded successfully.")
        return redirect("materials:list")
    return render(request, "materials/material_form.html", {"form": form, "role_label": _role_label(request.user)})


@role_required("ADMIN", "TEACHER", "STUDENT")
def material_download(request, pk):
    material = get_object_or_404(StudyMaterial.objects.select_related("classroom"), pk=pk)
    profile = get_profile(request.user)
    allowed = request.user.is_superuser or profile.role == Profile.Role.ADMIN
    if profile.role == Profile.Role.STUDENT:
        allowed = profile.classroom_id == material.classroom_id and profile.is_approved
    elif profile.role == Profile.Role.TEACHER:
        allowed = material.classroom.teachers.filter(pk=request.user.pk).exists()
    if not allowed:
        raise Http404
    return FileResponse(material.file.open("rb"), as_attachment=True, filename=material.file.name.rsplit("/", 1)[-1])


@role_required("ADMIN", "TEACHER")
def material_delete(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    profile = get_profile(request.user)
    allowed = request.user.is_superuser or profile.role == Profile.Role.ADMIN or material.uploaded_by_id == request.user.pk
    if allowed and request.method == "POST":
        material.file.delete(save=False)
        material.delete()
        messages.success(request, "Study material deleted.")
    return redirect("materials:list")
