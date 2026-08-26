from django.urls import path
from . import views

urlpatterns = [

    path('', views.login_view, name='login'),

    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),

    path('instructor-dashboard/', views.instructor_dashboard, name='instructor_dashboard'),

    path("all-students/", views.all_students, name="all_students"),

    path('risk-students/', views.risk_students, name='risk_students'),

    path('search-student/', views.search_student, name='search_student'),

    path("logout/", views.logout_view, name="logout"),


]