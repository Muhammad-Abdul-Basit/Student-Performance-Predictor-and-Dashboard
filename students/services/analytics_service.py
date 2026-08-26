from collections import Counter
from ..models import Student
from ..ml.predictor import predict_student
from django.db.models import Avg

def get_class_analytics():

    students = Student.objects.all()
    predictions = []
    student_grade_list = []

    # Grade → numeric score mapping (MIDPOINT APPROXIMATION)
    grade_score_map = {
        "A": 90,
        "A-": 82.5,
        "B+": 77.5,
        "B": 72.5,
        "B-": 69.5,
        "C": 64,
        "D": 58,
        "F": 45
    }

    total_score = 0
    total_count = 0

    for student in students:

        pred = predict_student(student, True)

        if pred != "Unknown":

            predictions.append(pred)

            student_grade_list.append({
                "Student_ID": student.Student_ID,
                "student_First_Name": student.student_First_Name,
                "student_Last_Name": student.student_Last_Name,
                "predicted_grade": pred
            })

            # Add to numeric score calculation
            # Get grades and count for class average calculation
            if pred in grade_score_map:
                total_score += grade_score_map[pred]
                total_count += 1

    # ---------------- EMPTY CASE ----------------
    if total_count == 0:
        return {
            "class_avg_grade": None,
            "class_avg_score": None,
            "class_status": "No Data",
            "students_at_risk": 0,
            "pie_data": {},
            "class_statistics": {},
            "predictions": [],
            "student_grade_list": []
        }

    # ---------------- CLASS AVERAGE SCORE ----------------
    class_avg_score = total_score / total_count

    # Convert score → approximate grade label
    if class_avg_score >= 85:
        class_avg_grade = "A"
    elif class_avg_score >= 80:
        class_avg_grade = "A-"
    elif class_avg_score >= 75:
        class_avg_grade = "B+"
    elif class_avg_score >= 71:
        class_avg_grade = "B"
    elif class_avg_score >= 68:
        class_avg_grade = "B-"
    elif class_avg_score >= 61:
        class_avg_grade = "C"
    elif class_avg_score >= 55:
        class_avg_grade = "D"
    else:
        class_avg_grade = "F"

    # ---------------- CLASS STATUS ----------------
    if class_avg_grade in ["A", "A-"]:
        class_status = "Excellent"
    elif class_avg_grade in ["B+", "B"]:
        class_status = "Satisfactory"
    elif class_avg_grade in ["B-", "C"]:
        class_status = "Needs Improvement"
    else:
        class_status = "Danger Zone"

    # ---------------- DISTRIBUTION ----------------
    excellent = sum(1 for i in predictions if i in ["A", "A-"])
    satisfactory = sum(1 for i in predictions if i in ["B+", "B"])
    needs_Improvements = sum(1 for i in predictions if i in ["B-", "C"])
    students_at_risk = sum(1 for i in predictions if i in ["D", "F"])

    pie_data = {
        "Excellent": excellent,
        "Satisfactory": satisfactory,
        "needs_Improvements": needs_Improvements,
        "Danger_Zone": students_at_risk
    }

# ---------------- HIGHEST ACHIEVED GRADE ----------------

    grade_order = ["A", "A-", "B+", "B", "B-", "C", "D", "F"]

    highest_achieved_grade = "No Grade"

    for grade in grade_order:

        if predictions.count(grade) > 0:

            highest_achieved_grade = grade
            break
    

    # ---------------- MODE GRADE ----------------

    if predictions:
        mode_grade = max(
        grade_order,
        key=lambda g: predictions.count(g)
        )

    else:
        mode_grade = "No Data"

    # ---------------- CLASS STATISTICS ----------------
    class_statistics = {
        "A": predictions.count("A"),
        "A-": predictions.count("A-"),
        "B+": predictions.count("B+"),
        "B": predictions.count("B"),
        "B-": predictions.count("B-"),
        "C": predictions.count("C"),
        "D": predictions.count("D"),
        "F": predictions.count("F"),
        "total_students": len(predictions),
        "highest_achieved_grade": highest_achieved_grade,
        "mode_grade": mode_grade 
    }

    return {
        "class_avg_grade": class_avg_grade,
        "class_avg_score": round(class_avg_score, 2),
        "class_status": class_status,
        "students_at_risk": students_at_risk,
        "pie_data": pie_data,
        "class_statistics": class_statistics,
        "predictions": predictions,
        "student_grade_list": student_grade_list
    }

def get_student_analytics(student, class_avg_grade, predictions):
    student_predicted_grade=predict_student(student, True)

    # Student satsifaction level, recommendations and areas for improving calculations
    if student_predicted_grade in ["A"]:
        student_level = "Excellent"
        student_recommendation = "Aim higher & mentor weak students"
        improve="Explore and Research Advance Topics"

    elif student_predicted_grade in ["A-"]:
        student_level = "Good"
        if student.attendance_percentage < 70 and student.quizzes_avg<70:
            improve="Improve Attendance and Quiz works"
        elif student.attendance_percentage < 70:
            improve="Improve Attendance and focus on project and final term"
        elif student.quizzes_avg<70:
            improve="Focus on Quizez, project and final term"
        elif student.midterm_score<70:
            improve="Your Midterm score is below 70%, Focus on next examinations"
        else:
            improve="Explore key Topics more deeply, focus on project and final term"
        student_recommendation = "Aim higher & mentor weak students"
        
    elif student_predicted_grade in ["B+", "B"]:
        student_level = "Satisfactory"
        if student.attendance_percentage < 70 and student.quizzes_avg<70:
            improve="Improve Attendance and Quiz works, focus on project and final term"
        elif student.attendance_percentage < 70:
            improve="Improve Attendance and focus on project and final term"
        elif student.quizzes_avg<70:
            improve="Fix Quizez preparation strategy, Focus on project and final term"
        elif student.midterm_score<70:
            improve="Your Midterm score is below 70%, Focus on next examinations"
        elif student.participation_score<55:
            improve="Your particpation in class is low, involved and Focus on next examinations"
        else:
            improve="Treat every small task like it affects your final grade"
        student_recommendation = "Improve performance & keep it up!"

    elif student_predicted_grade in ["B-"]:
        student_level = "Needs Improvement"
        if student.attendance_percentage < 70 and student.quizzes_avg<70:
            improve="Improve Attendance and Quiz works, focus on project and final term"
        elif student.attendance_percentage < 70:
            improve="Improve Attendance and focus on project and final term"
        elif student.quizzes_avg<70:
            improve="Fix Quizez preparation strategy, Focus on project and final term"
        elif student.midterm_score<70:
            improve="Your Midterm score is below 70%, Focus on next examinations"
        else:
            improve="Stay consistent, focus on structured preparation for project and final exams."
        student_recommendation = "Your foundation is incomplete, you need rebuilding, not just revision."

    elif student_predicted_grade in ["C"]:
        student_level = "Caution Zone"
        if student.attendance_percentage < 70 and student.quizzes_avg<70:
            improve="Improve Attendance and Quiz works, focus on project and final term"
        elif student.attendance_percentage < 70:
            improve="Improve Attendance and focus on project and final term"
        elif student.quizzes_avg<70:
            improve="Fix Quizez preparation strategy, Focus on project and final term"
        elif student.midterm_score<70:
            improve="Your Midterm score is below 70%, Focus on next examinations"
        else:
            improve="Performance is low. Immediate and consistent effort required across all academic components."
        student_recommendation = "Student is entering a risk area. Improve consistency and focus on weak areas."
    else:
        student_level = "Danger Zone"
        if student.attendance_percentage < 70 and student.quizzes_avg<70:
            improve="Performance is critically low, Improve Attendance and quiz works, Focus on Project and Final term"
        else:
            improve="Focus on Project and Final term"
        student_recommendation = "Required extra classes, Improve attendance, pay attention"

        # Student learning style or behavior identification section
    student_style=""
    student_problem=""
    if (student.attendance_percentage>70 ):
        if(student.participation_score>60) and (student.quizzes_avg < 65 or student.midterm_score < 60):
            student_style="Active Learner"
            student_problem="Poor exam strategy"
        elif( student.participation_score<50) and (student.quizzes_avg > 65 and student.midterm_score > 70):
            student_style="Introvert Learner"
            student_problem="Risk of Weak communication & collaboration skills"
        elif( student.participation_score<50) and (student.quizzes_avg < 65 and student.midterm_score < 60):
            student_style="Absent Mind"
            student_problem="Risk of failure, Weak communication & collaboration skills"

        elif( student.participation_score<50) and (student.quizzes_avg < 65 and student.assignments_avg<60):
            student_style="Disengaged Learner"
            student_problem="High failure risk"

        elif( student.participation_score>50) and (student.quizzes_avg > 65 and student.midterm_score > 70):
              student_style="Consistent and Social Learner"
              student_problem="Risk of burnout"

    elif (student.attendance_percentage<70 ):
        if(student.participation_score<55)and (student.quizzes_avg > 70 and student.midterm_score > 70):
            student_style="Independent Learner"
            student_problem="Weak collaboration & academic integration"
        elif( student.participation_score<50) and (student.quizzes_avg < 65 and student.assignments_avg<60):
            student_style="Disengaged Learner"
            student_problem="High failure risk"
        elif( student.participation_score<50) and (student.quizzes_avg > 65 and student.midterm_score > 70):
            student_style="Introvert Learner"
            student_problem="Risk of Weak communication & collaboration skills"
        elif( student.participation_score<50) and (student.quizzes_avg < 65 and student.midterm_score < 60):
            student_style="Absent Mind"
            student_problem="Risk of failure, Weak communication & collaboration skills"

    elif(student.attendance_percentage<60 and student.quizzes_avg < 60) and ( student.midterm_score < 60 or student.midterm_score < 60):
        student_style="Disengaged Learner"
        student_problem="High failure risk"
    elif( student.assignments_avg<60) and (student.quizzes_avg > 70 or student.midterm_score > 75):
        student_style="Cramer/Last minute Learner"
        student_problem="Relies on short-term memorization instead of deep learning."
    elif( student.assignments_avg>70 and student.attendance_percentage>70) and (student.quizzes_avg < 60 or student.midterm_score < 60):
        student_style="Hard Working, but struggling"
        student_problem="Ineffective study method"
    elif(student.attendance_percentage<65 and student.participation_score<55) and (student.quizzes_avg > 70 and student.midterm_score > 70):
        student_style="Independent Learner"
        student_problem="Weak collaboration & academic integration"
    if student_predicted_grade in ["C", "D", "F"]:
        if(student.attendance_percentage<65):
            student_style="Absent Student"
            student_problem="High failure risk"
        elif(student.participation_score<55):
            student_style="Absent Mind"
            student_problem="Risk of failure, Weak communication & collaboration skills"
        elif(student.assignments_avg<60):
            student_style="Underperforming students"
            student_problem="Poor understanding of subjects"
        elif(student.quizzes_avg < 60 or student.midterm_score < 60):
            student_style="Low-performing student"
            student_problem="Risk of failing the course"
    else:
            student_style="Balance Learner"
            student_problem="Needs closer evaluation"
        # Percentile calculation

    grade_order = ["A", "A-", "B+", "B", "B-", "C", "D", "F"]
    student_index=grade_order.index(student_predicted_grade)

    below_or_equal=0
    for i in predictions:
        if grade_order.index(i)>=student_index:
            below_or_equal=below_or_equal+1
    
    total_students=len(predictions)

    percentile=round((below_or_equal/total_students)*100, 3)
        

    return{
            "student_predicted_grade": student_predicted_grade,
            "class_avg_grade": class_avg_grade,
            "student_level": student_level,
            "student_recommendation":student_recommendation,
            "percentile": percentile,
            "improve":improve,
            "student_style":student_style,
            "student_problem":student_problem
        }

def get_class_avgs():
    data = Student.objects.aggregate(
        attendance_avg=Avg('attendance_percentage'),
        assignments_avg=Avg('assignments_avg'),
        quizzes_avg=Avg('quizzes_avg'),
        participation_avg=Avg('participation_score'),
        midterm_avg=Avg('midterm_score')
    )

    return data