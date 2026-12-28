from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from datetime import date, datetime

from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import Profile
from accounts.views import get_profile, role_required
from materials.models import StudyMaterial

from .forms import AssessmentForm, SchoolClassForm, StudentClassForm, TeacherCreateForm
from .models import Announcement, Assessment, Attendance, SchoolClass


def home(request):
    return render(request, "home.html")


@login_required(login_url="accounts:login")
def dashboard(request):
    profile = get_profile(request.user)
    if not request.user.is_superuser and profile and profile.role == "STUDENT" and not profile.is_approved:
        return redirect("accounts:pending")
    role = "Administrator" if request.user.is_superuser else profile.get_role_display()
    is_admin = request.user.is_superuser or profile.role == Profile.Role.ADMIN
    context = {
        "role_label": role,
        "is_admin": is_admin,
        "class_count": SchoolClass.objects.count(),
        "teacher_count": Profile.objects.filter(role=Profile.Role.TEACHER).count(),
        "student_count": Profile.objects.filter(role=Profile.Role.STUDENT, is_approved=True).count(),
        "pending_student_count": Profile.objects.filter(role=Profile.Role.STUDENT, is_approved=False).count(),
        "pending_students": Profile.objects.filter(
            role=Profile.Role.STUDENT, is_approved=False
        ).select_related("user", "classroom").order_by("-created_at")[:5],
        "recent_classes": SchoolClass.objects.prefetch_related("teachers").order_by("-created_at")[:4],
    }
    if profile.role == Profile.Role.TEACHER:
        assigned_classes = SchoolClass.objects.filter(teachers=request.user)
        context.update({
            "assigned_classes": assigned_classes,
            "my_class_count": assigned_classes.count(),
            "my_material_count": StudyMaterial.objects.filter(uploaded_by=request.user).count(),
            "my_announcement_count": Announcement.objects.filter(classroom__isnull=True).count() + Announcement.objects.filter(classroom__in=assigned_classes).count(),
        })
    elif profile.role == Profile.Role.STUDENT:
        student_records = Attendance.objects.filter(student=profile)
        present = student_records.filter(status=Attendance.Status.PRESENT).count()
        total = student_records.count()
        context.update({
            "my_classroom": profile.classroom,
            "my_material_count": StudyMaterial.objects.filter(classroom=profile.classroom).count() if profile.classroom_id else 0,
            "my_announcement_count": Announcement.objects.filter(classroom__isnull=True).count() + Announcement.objects.filter(classroom=profile.classroom).count() if profile.classroom_id else Announcement.objects.filter(classroom__isnull=True).count(),
            "my_attendance_percentage": round((present / total) * 100, 1) if total else 0,
        })
    return render(request, "dashboard.html", context)


@role_required("ADMIN")
def class_list(request):
    return render(request, "school/class_list.html", {"classes": SchoolClass.objects.prefetch_related("teachers")})


@role_required("ADMIN")
def class_create(request):
    form = SchoolClassForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Class created successfully.")
        return redirect("school:class_list")
    return render(request, "school/class_form.html", {"form": form, "page_title": "Create a class"})


@role_required("ADMIN")
def class_edit(request, pk):
    classroom = get_object_or_404(SchoolClass, pk=pk)
    form = SchoolClassForm(request.POST or None, instance=classroom)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Class details updated.")
        return redirect("school:class_list")
    return render(request, "school/class_form.html", {"form": form, "page_title": "Edit class"})


@role_required("ADMIN")
def teacher_list(request):
    teachers = Profile.objects.filter(role=Profile.Role.TEACHER).select_related("user").prefetch_related("user__assigned_school_classes")
    return render(request, "school/teacher_list.html", {"teachers": teachers})


@role_required("ADMIN")
def teacher_create(request):
    form = TeacherCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Teacher account created and classes assigned.")
        return redirect("school:teacher_list")
    return render(request, "school/teacher_form.html", {"form": form})


@role_required("ADMIN")
def student_list(request):
    students = Profile.objects.filter(role=Profile.Role.STUDENT).select_related("user", "classroom")
    return render(request, "school/student_list.html", {"students": students, "classrooms": SchoolClass.objects.all()})


@role_required("ADMIN")
def student_edit(request, pk):
    student = get_object_or_404(Profile.objects.select_related("user"), pk=pk, role=Profile.Role.STUDENT)
    form = StudentClassForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Student approval and class assignment updated.")
        return redirect("school:student_list")
    return render(request, "school/student_form.html", {"form": form, "student": student})


def _attendance_classes(user):
    if user.is_superuser or get_profile(user).role == Profile.Role.ADMIN:
        return SchoolClass.objects.all()
    return SchoolClass.objects.filter(teachers=user)


def _role_label(user):
    if user.is_superuser:
        return "Administrator"
    return get_profile(user).get_role_display()


@role_required("TEACHER", "ADMIN")
def attendance_home(request):
    classrooms = _attendance_classes(request.user)
    selected_class = classrooms.filter(pk=request.GET.get("class_id")).first() if request.GET.get("class_id") else classrooms.first()
    selected_date = request.GET.get("date", date.today().isoformat())
    try:
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
    except ValueError:
        selected_date = date.today()
    recent_records = Attendance.objects.filter(classroom__in=classrooms).select_related("student__user", "classroom")[:8]
    return render(request, "school/attendance_home.html", {
        "classrooms": classrooms,
        "selected_class": selected_class,
        "selected_date": selected_date,
        "recent_records": recent_records,
        "role_label": _role_label(request.user),
    })


@role_required("TEACHER", "ADMIN")
def attendance_mark(request, pk):
    classroom = get_object_or_404(_attendance_classes(request.user), pk=pk)
    selected_date = request.POST.get("date") or request.GET.get("date") or date.today().isoformat()
    try:
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
    except ValueError:
        selected_date = date.today()
    students = Profile.objects.filter(
        role=Profile.Role.STUDENT,
        is_approved=True,
        classroom=classroom,
    ).select_related("user")
    existing = {
        record.student_id: record.status
        for record in Attendance.objects.filter(classroom=classroom, date=selected_date)
    }
    if request.method == "POST":
        for student in students:
            status = request.POST.get(f"status_{student.pk}", Attendance.Status.ABSENT)
            if status not in {Attendance.Status.PRESENT, Attendance.Status.ABSENT}:
                status = Attendance.Status.ABSENT
            Attendance.objects.update_or_create(
                student=student,
                date=selected_date,
                defaults={"classroom": classroom, "status": status, "marked_by": request.user},
            )
        messages.success(request, f"Attendance saved for {classroom} on {selected_date:%d %b %Y}.")
        return redirect(f"/attendance/mark/{classroom.pk}/?date={selected_date.isoformat()}")
    return render(request, "school/attendance_mark.html", {
        "classroom": classroom,
        "students": [{"profile": student, "status": existing.get(student.pk, Attendance.Status.PRESENT)} for student in students],
        "selected_date": selected_date,
        "existing": existing,
        "role_label": _role_label(request.user),
    })


@role_required("STUDENT")
def my_attendance(request):
    profile = get_profile(request.user)
    records = Attendance.objects.filter(student=profile).select_related("classroom")
    present_count = records.filter(status=Attendance.Status.PRESENT).count()
    absent_count = records.filter(status=Attendance.Status.ABSENT).count()
    total_count = present_count + absent_count
    percentage = round((present_count / total_count) * 100, 1) if total_count else 0
    return render(request, "school/my_attendance.html", {
        "records": records,
        "present_count": present_count,
        "absent_count": absent_count,
        "total_count": total_count,
        "percentage": percentage,
        "role_label": _role_label(request.user),
    })


@role_required("ADMIN", "TEACHER", "STUDENT")
def announcement_list(request):
    profile = get_profile(request.user)
    announcements = Announcement.objects.select_related("classroom", "created_by")
    if profile.role == Profile.Role.STUDENT:
        announcements = announcements.filter(classroom__isnull=True) | announcements.filter(classroom=profile.classroom)
    elif profile.role == Profile.Role.TEACHER:
        assigned = SchoolClass.objects.filter(teachers=request.user)
        announcements = announcements.filter(classroom__isnull=True) | announcements.filter(classroom__in=assigned)
    return render(request, "school/announcement_list.html", {
        "announcements": announcements.distinct(),
        "role_label": _role_label(request.user),
        "is_admin": profile.role == Profile.Role.ADMIN or request.user.is_superuser,
    })


@role_required("ADMIN")
def announcement_create(request):
    classrooms = SchoolClass.objects.all()
    if request.method == "POST":
        classroom_id = request.POST.get("classroom") or None
        classroom = classrooms.filter(pk=classroom_id).first() if classroom_id else None
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "").strip()
        if title and content:
            Announcement.objects.create(title=title, content=content, classroom=classroom, created_by=request.user)
            messages.success(request, "Announcement published successfully.")
            return redirect("school:announcement_list")
        messages.error(request, "Add a title and message before publishing.")
    return render(request, "school/announcement_form.html", {"classrooms": classrooms, "role_label": _role_label(request.user)})


@role_required("ADMIN")
def announcement_delete(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    if request.method == "POST":
        announcement.delete()
        messages.success(request, "Announcement removed.")
    return redirect("school:announcement_list")


@role_required("ADMIN", "TEACHER", "STUDENT")
def assessment_list(request):
    profile = get_profile(request.user)
    assessments = Assessment.objects.select_related("classroom", "created_by")
    if profile.role == Profile.Role.STUDENT:
        assessments = assessments.filter(classroom=profile.classroom, classroom__isnull=False)
    elif profile.role == Profile.Role.TEACHER:
        assessments = assessments.filter(classroom__teachers=request.user)
    return render(request, "school/assessment_list.html", {
        "assessments": assessments,
        "role_label": _role_label(request.user),
        "is_admin": profile.role == Profile.Role.ADMIN or request.user.is_superuser,
        "is_teacher": profile.role == Profile.Role.TEACHER,
    })


@role_required("ADMIN", "TEACHER")
def assessment_create(request):
    profile = get_profile(request.user)
    form = AssessmentForm(request.POST or None)
    if profile.role == Profile.Role.TEACHER and not request.user.is_superuser:
        form.fields["classroom"].queryset = SchoolClass.objects.filter(teachers=request.user)
    else:
        form.fields["classroom"].queryset = SchoolClass.objects.all()
    if request.method == "POST" and form.is_valid():
        assessment = form.save(commit=False)
        assessment.created_by = request.user
        assessment.save()
        messages.success(request, "Assessment created for the selected class.")
        return redirect("school:assessment_list")
    return render(request, "school/assessment_form.html", {
        "form": form,
        "role_label": _role_label(request.user),
    })
