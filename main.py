import tkinter as tk

from crud_student import student_crud_window
from crud_department import department_crud_window
from crud_course import course_crud_window
from crud_course_activity import course_activity_crud_window
from crud_instructor import instructor_crud_window
from crud_exam import exam_crud_window
from crud_reservation import reservation_crud_window
from crud_attendance import attendance_crud_window
from crud_marks import marks_crud_window
from crud_enrollment import enrollment_crud_window
from reports_queries import reports_submenu_window
from crud_teaching_assignment import teaching_assignment_window
from audit_submenu import audit_submenu_window 


def main_window():
    root = tk.Tk()
    root.title("University Management System")
    root.geometry("500x600")

    tk.Label(root, text="University Management System", font=("Arial", 16)).pack(pady=20)

    tk.Button(root, text="Manage Students", width=30, command=student_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Departments", width=30, command=department_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Courses", width=30, command=course_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Course Activities", width=30, command=course_activity_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Instructors", width=30, command=instructor_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Exams", width=30, command=exam_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Exam Reservations", width=30, command=reservation_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Attendance", width=30, command=attendance_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Marks", width=30, command=marks_crud_window).pack(pady=5)
    tk.Button(root, text="Manage Enrollments", width=30, command=enrollment_crud_window).pack(pady=5)

    tk.Button(root, text="Reports & Queries", width=30, command=reports_submenu_window).pack(pady=10)
    tk.Button(root, text="Manage Module Assignment",command= teaching_assignment_window ).pack(pady=5)
    tk.Button(root, text="Audit Logs", command=audit_submenu_window).pack(pady=10)
    root.mainloop()

if __name__ == "__main__":
    main_window()
