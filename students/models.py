from django.db import models

class Student (models.Model):
    Student_ID = models.CharField(max_length=7, primary_key=True, db_column="Student_ID")
    student_First_Name = models.CharField(max_length=40, db_column="First_Name")
    student_Last_Name = models.CharField(max_length=40, db_column="Last_Name")
    student_Gender = models.IntegerField(db_column="Gender")            # 0/1
    student_Age = models.IntegerField(db_column="Age")
    student_Department = models.IntegerField(db_column="Department")
    attendance_percentage = models.FloatField(db_column="Attendance_Percentage")
    midterm_score = models.FloatField(db_column="Midterm_Score")
    final_score = models.FloatField(db_column="Final_Score")
    assignments_avg = models.FloatField(db_column="Assignments_Avg")
    quizzes_avg = models.FloatField(db_column="Quizzes_Avg")
    participation_score = models.FloatField(db_column="Participation_Score")
    projects_score = models.FloatField(db_column="Projects_Score")
    password_hash = models.CharField(max_length=255, db_column="password_hash")
    def __str__(self):
        return f"{self.student_First_Name} {self.student_Last_Name}"
    

    class Meta:
        db_table = "students"
        managed = False


class Instructor(models.Model):

    instructor_id = models.CharField(max_length=10, primary_key=True, db_column="instructor_id")
    name = models.CharField(max_length=100, db_column="name")
    email = models.EmailField(db_column="email")
    password_hash = models.CharField(max_length=255, db_column="password_hash")

    class Meta:
        db_table = "instructors"
        managed = False