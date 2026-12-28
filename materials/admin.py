from django.contrib import admin

from .models import StudyMaterial


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "classroom", "uploaded_by", "uploaded_at")
    list_filter = ("classroom", "uploaded_at")
    search_fields = ("title", "description")
