from django import forms
from django.contrib.auth.models import User

from accounts.models import Profile

from .models import Assessment, SchoolClass


class SchoolClassForm(forms.ModelForm):
    teachers = forms.ModelMultipleChoiceField(
        queryset=User.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Assigned teachers",
        help_text="Select the teachers who can manage this class attendance.",
    )

    class Meta:
        model = SchoolClass
        fields = ("name", "section", "academic_year", "room", "teachers")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Example: Grade 8"}),
            "section": forms.TextInput(attrs={"placeholder": "A"}),
            "academic_year": forms.TextInput(attrs={"placeholder": "2026-27"}),
            "room": forms.TextInput(attrs={"placeholder": "Room 204"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["teachers"].queryset = User.objects.filter(
            profile__role=Profile.Role.TEACHER,
            profile__is_approved=True,
        ).order_by("first_name", "last_name", "username")


class TeacherCreateForm(forms.Form):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(min_length=8, widget=forms.PasswordInput)
    assigned_classes = forms.ModelMultipleChoiceField(
        queryset=SchoolClass.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_classes"].queryset = SchoolClass.objects.all()

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("That username is already in use.")
        return username

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
        )
        profile = user.profile
        profile.role = Profile.Role.TEACHER
        profile.is_approved = True
        profile.save(update_fields=["role", "is_approved"])
        user.assigned_school_classes.set(self.cleaned_data["assigned_classes"])
        return user


class StudentClassForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("classroom", "is_approved")
        labels = {"classroom": "Assigned class", "is_approved": "Approved"}
        widgets = {"classroom": forms.Select}


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ("title", "subject", "instructions", "classroom", "due_date", "max_marks")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Example: Mathematics Unit Test"}),
            "subject": forms.TextInput(attrs={"placeholder": "Example: Mathematics"}),
            "instructions": forms.Textarea(attrs={"rows": 5, "placeholder": "Add instructions for students..."}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }
