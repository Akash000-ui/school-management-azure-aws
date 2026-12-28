from django import forms

from .models import StudyMaterial


class StudyMaterialForm(forms.ModelForm):
    class Meta:
        model = StudyMaterial
        fields = ("title", "description", "classroom", "file")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Example: Algebra revision notes"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "What should students know about this resource?"}),
        }
