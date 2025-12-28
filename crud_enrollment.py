import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

# ===============================
# Database helpers
# ===============================

def get_all_departments():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT department_id, name
                FROM department
                ORDER BY department_id
            """)
            return cur.fetchall()


def get_courses_by_department(department_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT course_id, name
                FROM course
                WHERE department_id=%s
                ORDER BY course_id
            """, (department_id,))
            return cur.fetchall()


def get_all_students():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT student_id, last_name
                FROM student
                ORDER BY student_id
            """)
            return cur.fetchall()


def get_all_enrollments():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    student_id,
                    course_id,
                    department_id,
                    enrollment_date
                FROM enrollment
                ORDER BY student_id, department_id
            """)
            return cur.fetchall()

# ===============================
# CRUD functions
# ===============================

def add_enrollment(student_id, course_id, department_id, enroll_date):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO enrollment
                    (student_id, course_id, department_id, enrollment_date)
                    VALUES (%s, %s, %s, %s)
                """, (student_id, course_id, department_id, enroll_date))
            conn.commit()
        messagebox.showinfo("Success", "Enrollment added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def delete_enrollment(student_id, course_id, department_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM enrollment
                    WHERE student_id=%s
                      AND course_id=%s
                      AND department_id=%s
                """, (student_id, course_id, department_id))
            conn.commit()
        messagebox.showinfo("Success", "Enrollment deleted")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ===============================
# GUI
# ===============================

def enrollment_crud_window():
    window = tk.Toplevel()
    window.title("Enrollment Management")
    window.geometry("900x500")

    # -------- Student --------
    tk.Label(window, text="Student").grid(row=0, column=0, padx=5, pady=5)
    student_cb = ttk.Combobox(window, state="readonly", width=30)
    student_cb.grid(row=0, column=1, padx=5, pady=5)

    # -------- Department --------
    tk.Label(window, text="Department").grid(row=1, column=0, padx=5, pady=5)
    dept_cb = ttk.Combobox(window, state="readonly", width=30)
    dept_cb.grid(row=1, column=1, padx=5, pady=5)

    # -------- Course --------
    tk.Label(window, text="Course").grid(row=2, column=0, padx=5, pady=5)
    course_cb = ttk.Combobox(window, state="readonly", width=40)
    course_cb.grid(row=2, column=1, padx=5, pady=5)

    # -------- Date --------
    tk.Label(window, text="Enrollment Date (YYYY-MM-DD)").grid(row=3, column=0, padx=5, pady=5)
    date_entry = tk.Entry(window)
    date_entry.grid(row=3, column=1, padx=5, pady=5)

    # -------- Treeview --------
    columns = ("StudentID", "CourseID", "DepartmentID", "Date")
    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=180)

    tree.grid(row=5, column=0, columnspan=4, padx=10, pady=10)

    # -------- Load data --------
    students = get_all_students()
    student_cb["values"] = [f"{s[0]}: {s[1]}" for s in students]

    departments = get_all_departments()
    dept_cb["values"] = [f"{d[0]}: {d[1]}" for d in departments]

    def load_courses(event):
        dept_id = int(dept_cb.get().split(":")[0])
        courses = get_courses_by_department(dept_id)
        course_cb["values"] = [f"{c[0]}: {c[1]}" for c in courses]

    dept_cb.bind("<<ComboboxSelected>>", load_courses)

    def refresh_tree():
        tree.delete(*tree.get_children())
        for row in get_all_enrollments():
            tree.insert("", tk.END, values=row)

    # -------- Buttons --------
    tk.Button(
        window,
        text="Add",
        width=12,
        command=lambda: [
            add_enrollment(
                int(student_cb.get().split(":")[0]),
                int(course_cb.get().split(":")[0]),
                int(dept_cb.get().split(":")[0]),
                date_entry.get()
            ),
            refresh_tree()
        ]
    ).grid(row=4, column=0, pady=5)

    tk.Button(
        window,
        text="Delete",
        width=12,
        command=lambda: [
            delete_enrollment(
                tree.item(tree.focus())["values"][0],
                tree.item(tree.focus())["values"][1],
                tree.item(tree.focus())["values"][2]
            ),
            refresh_tree()
        ]
    ).grid(row=4, column=1, pady=5)

    tk.Button(
        window,
        text="Refresh",
        width=12,
        command=refresh_tree
    ).grid(row=4, column=2, pady=5)

    refresh_tree()

