from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("classes/", views.class_list, name="class_list"),
    path("classes/add/", views.class_create, name="class_create"),
    path("classes/<int:pk>/edit/", views.class_edit, name="class_edit"),
    path("teachers/", views.teacher_list, name="teacher_list"),
    path("teachers/add/", views.teacher_create, name="teacher_create"),
    path("students/", views.student_list, name="student_list"),
    path("students/<int:pk>/edit/", views.student_edit, name="student_edit"),
    path("attendance/", views.attendance_home, name="attendance_home"),
    path("attendance/mark/<int:pk>/", views.attendance_mark, name="attendance_mark"),
    path("attendance/my/", views.my_attendance, name="my_attendance"),
    path("announcements/", views.announcement_list, name="announcement_list"),
    path("announcements/add/", views.announcement_create, name="announcement_create"),
    path("announcements/<int:pk>/delete/", views.announcement_delete, name="announcement_delete"),
    path("assessments/", views.assessment_list, name="assessment_list"),
    path("assessments/add/", views.assessment_create, name="assessment_create"),
]
