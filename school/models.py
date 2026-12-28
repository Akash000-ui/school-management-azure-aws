from django.db import models


class SchoolClass(models.Model):
    name = models.CharField(max_length=80, help_text="Example: Grade 8")
    section = models.CharField(max_length=20, default="A")
    academic_year = models.CharField(max_length=20, default="2026-27")
    room = models.CharField(max_length=30, blank=True)
    teachers = models.ManyToManyField(
        "auth.User",
        blank=True,
        related_name="assigned_school_classes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("name", "section")
        constraints = [
            models.UniqueConstraint(
                fields=("name", "section", "academic_year"),
                name="unique_school_class",
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.section} ({self.academic_year})"


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Present"
        ABSENT = "ABSENT", "Absent"

    student = models.ForeignKey(
        "accounts.Profile",
        on_delete=models.CASCADE,
        related_name="attendance_records",
        limit_choices_to={"role": "STUDENT"},
    )
    classroom = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, related_name="attendance_records")
    date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices)
    marked_by = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True, related_name="marked_attendance")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-date", "student__user__last_name", "student__user__first_name")
        constraints = [
            models.UniqueConstraint(fields=("student", "date"), name="unique_student_attendance_date")
        ]

    def __str__(self):
        return f"{self.student.user.get_username()} · {self.date} · {self.get_status_display()}"


class Announcement(models.Model):
    title = models.CharField(max_length=160)
    content = models.TextField()
    classroom = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="announcements",
        help_text="Leave empty to show this announcement to the whole school.",
    )
    created_by = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True, related_name="announcements_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title


class Assessment(models.Model):
    title = models.CharField(max_length=160)
    subject = models.CharField(max_length=80)
    instructions = models.TextField(blank=True)
    classroom = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name="assessments",
    )
    created_by = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="assessments_created",
    )
    due_date = models.DateField(null=True, blank=True)
    max_marks = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("due_date", "-created_at")

    def __str__(self):
        return f"{self.title} - {self.classroom}"
