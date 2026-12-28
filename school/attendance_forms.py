from datetime import date

from django import forms

from .models import Attendance, SchoolClass


class AttendanceDateForm(forms.Form):
    date = forms.DateField(
        initial=date.today,
        widget=forms.DateInput(attrs={"type": "date"}),
    )


class AttendanceStatusForm(forms.Form):
    status = forms.ChoiceField(
        choices=Attendance.Status.choices,
        widget=forms.RadioSelect,
    )
