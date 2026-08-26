from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import Avg
from django.contrib.auth import logout
from django.shortcuts import redirect
from .models import Student, Instructor
from .services.analytics_service import get_class_analytics, get_student_analytics,get_class_avgs
from .ml.predictor import grade_reverse_map, predict_student

from django.views.decorators.cache import never_cache

import json
# Create your views here.
def login_view(request):

    # GET ERROR FROM SESSION

    error = request.session.pop('login_error', None)

    if request.method == "POST":

        user_id = request.POST.get("userId")
        password = request.POST.get("password")

        # STUDENT LOGIN

        try:

            student = Student.objects.get(
                Student_ID=user_id,
                password_hash=password
            )

            request.session['student_id'] = student.Student_ID

            return redirect("student_dashboard")

        except Student.DoesNotExist:
            pass

        # INSTRUCTOR LOGIN

        try:

            instructor = Instructor.objects.get(
                instructor_id=user_id,
                password_hash=password
            )

            request.session['instructor_id'] = instructor.instructor_id

            return redirect("instructor_dashboard")

        except Instructor.DoesNotExist:

            # SAVE ERROR IN SESSION

            request.session['login_error'] = \
            'Invalid ID or Password'

            return redirect('login')

    # NORMAL PAGE LOAD

    return render(
        request,
        'students/LogIn.html',
        {'error': error}
    )
# ---------------- Student Dashboard ----------------
@never_cache
def student_dashboard(request):

    """
    Handles two cases:

    1. Student login -> use session student_id
    2. Instructor search -> use GET parameter id
    """
    student_id=request.GET.get("id")
    if not student_id:
        student_id=request.session.get("student_id")
    if not student_id:
         return redirect("login")
    student=Student.objects.filter(Student_ID=student_id).first()
    if not student:
        return redirect ("instructor_dashboard")
    labels = [
        'Attendance',
        'Assignments',
        'Quizzes',
        'Participation',
        'MidTerm'
    ]
    data=[
        float(student.attendance_percentage or 0),
        float(student.assignments_avg or 0),
        float(student.quizzes_avg or 0),
        float(student.participation_score or 0),
        float(student.midterm_score or 0)
    ]
    field_of_study=student.student_Department
    class_analytics = get_class_analytics()
    class_avg_grade = class_analytics.get("class_avg_grade")
    predictions=class_analytics.get("predictions")
    student_analytics=get_student_analytics(student, class_avg_grade, predictions) or {}

    return render (
        request,
        'students/student_dashboard.html',
        {
            "student":student,
            "labels":json.dumps(labels),
            "data":json.dumps(data),
            "student_grade":student_analytics.get("student_predicted_grade"),
            "class_avg_grade":student_analytics.get("class_avg_grade"),
            "student_level":student_analytics.get("student_level"),
            "percentile":student_analytics.get("percentile"),
            "student_recommendation":student_analytics.get("student_recommendation"),
            "improve":student_analytics.get("improve"),
            "student_style":student_analytics.get("student_style"),
            "student_problem":student_analytics.get("student_problem"),
            "field_of_study":field_of_study,
            
        }
    )

# ---------------- Instructor Dashboard ----------------
@never_cache
def instructor_dashboard(request):
    instructor_id = request.session.get("instructor_id")
    if not instructor_id:
        return redirect ('login')
    
    averages=get_class_avgs()

    labels = [
        'Attendance',
        'Assignments',
        'Quizzes',
        'Participation',
        'Midterm'
    ]
    data=[
        float(averages.get("attendance_avg")),
        float(averages.get("assignments_avg")),
        float(averages.get("quizzes_avg")),
        float(averages.get("participation_avg")),
        float(averages.get("midterm_avg"))
    ]

    max_index = data.index(max(data))
    min_index = data.index(min(data))

    highest_metric = {
    "name": labels[max_index],
    "value": round(data[max_index], 2)
    }

    lowest_metric = {
    "name": labels[min_index],
    "value": round (data[min_index], 2)
    }
    class_analytics=get_class_analytics() or {}

    return render(
        request,
        "students/instructor_dashboard.html",
        {
            'labels': json.dumps(labels),
            'data': json.dumps(data),
            "class_avg_grade": class_analytics.get("class_avg_grade"),
            "class_status": class_analytics.get("class_status"),
            "students_at_risk":class_analytics.get("students_at_risk"),
            "pie_data":class_analytics.get("pie_data"),
            "class_statistics":class_analytics.get("class_statistics"),
            "student_grade_list":class_analytics.get("student_grade_list"),
            "class_avg_score":class_analytics.get("class_avg_score"),
            "highest_metric": highest_metric,
            "lowest_metric": lowest_metric,
        }

    )

# ---------------- Risk Students Page ----------------
# ---------------- Risk Students Page ----------------

def risk_students(request):

    students = Student.objects.all()

    risk_students_list = []

    for s in students:

        pred = predict_student(s, True)

        if pred in [ "D", "F"]:

            risk_students_list.append({

                "id":
                s.Student_ID,

                "name":
                f"{s.student_First_Name} {s.student_Last_Name}",

                "predicted_grade":
                pred

            })

    return render(

        request,

        "students/risk_students.html",

        {
            "risk_students": risk_students_list
        }

    )

# ---------------- Instructor Search Student ----------------
def search_student(request):

    query = request.GET.get("q", "")

    students = (
        Student.objects.filter(Student_ID__icontains=query) |
        Student.objects.filter(student_First_Name__icontains=query) |
        Student.objects.filter(student_Last_Name__icontains=query)
    )

    result = []

    for s in students:

        result.append({
            "id": s.Student_ID,
            "name": f"{s.student_First_Name} {s.student_Last_Name}"
        })
    return JsonResponse({"students": result})


def logout_view(request):
    if request.method == "POST":
        logout(request)   # clears Django session/auth
        request.session.flush()  # extra safety (your custom session keys too)
        return redirect("login")  # send user back to login page

    return redirect("login")
def all_students(request):

    class_analytics = get_class_analytics()

    student_grade_list = class_analytics.get("student_grade_list", [])

    return render(
        request,
        "students/all_students.html",
        {
            "student_grade_list": student_grade_list,
            "class_avg_grade": class_analytics.get("class_avg_grade"),
            "class_statistics":class_analytics.get("class_statistics")
        }
    )