from django.conf import settings
from django.db import models


class StudyMaterial(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    classroom = models.ForeignKey("school.SchoolClass", on_delete=models.CASCADE, related_name="study_materials")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="study_materials")
    file = models.FileField(upload_to="study_materials/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-uploaded_at",)

    def __str__(self):
        return self.title
