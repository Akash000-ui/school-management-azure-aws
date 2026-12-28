from django.contrib import admin

from .models import Announcement, Attendance, SchoolClass


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "section", "academic_year", "room")
    list_filter = ("academic_year",)
    search_fields = ("name", "section")
    filter_horizontal = ("teachers",)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "classroom", "date", "status", "marked_by", "updated_at")
    list_filter = ("status", "date", "classroom")
    search_fields = ("student__user__username", "student__user__first_name", "student__user__last_name")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "classroom", "created_by", "created_at")
    list_filter = ("classroom", "created_at")
    search_fields = ("title", "content")
