import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

# ======================================================
# ---------------- SQL QUERY FUNCTIONS ----------------
# ======================================================

def get_students_by_group():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT "group", section, student_id, last_name, first_name
                    FROM student
                    ORDER BY "group"
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def get_students_by_section():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT section, "group", student_id, last_name, first_name
                    FROM student
                    ORDER BY section
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def get_students_timetable_by_section_group():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT s.section, s."group", s.student_id, r.course_id, r.activityname,
                           r.building, r.roomno, r.reservdate, r.starttime, r.endtime
                    FROM student s
                    JOIN enrollment e ON s.student_id = e.student_id
                    LEFT JOIN reservation r 
                    ON e.course_id = r.course_id AND e.department_id = r.department_id
                    ORDER BY s.section, s."group", r.starttime
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def get_instructors_timetable():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT i.instructor_id, i.last_name, i.first_name,
                           r.course_id, r.activityname, r.building, r.roomno,
                           r.reservdate, r.starttime, r.endtime
                    FROM instructor i
                    LEFT JOIN reservation r ON i.instructor_id = r.instructor_id
                    ORDER BY i.instructor_id, r.reservdate, r.starttime
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def get_passed_students(disqualifying_mark=10):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT s.student_id, s.last_name, s.first_name,
                           AVG(m.markvalue) AS avg_mark
                    FROM student s
                    JOIN marks m ON s.student_id = m.student_id
                    GROUP BY s.student_id, s.last_name, s.first_name
                    HAVING AVG(m.markvalue) >= %s
                """, (disqualifying_mark,))
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

# ======================================================
# ---------------- REPORTS SUB MENU -------------------
# ======================================================

def reports_submenu_window():
    window = tk.Toplevel()
    window.title("Reports & Queries")
    window.geometry("1200x600")

    # ---------- Buttons Frame ----------
    buttons_frame = tk.Frame(window)
    buttons_frame.pack(pady=5)

    # ---------- Treeview ----------
    tree = ttk.Treeview(window)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # ---------- Refresh Function ----------
    def refresh_tree(data, column_names=None):
        tree.delete(*tree.get_children())
        if not data:
            tree["columns"] = []
            return
        if not column_names:
            column_names = [f"Col{i}" for i in range(len(data[0]))]

        # Set columns to actual names
        tree["columns"] = column_names
        tree["show"] = "headings"
        for col in column_names:
            tree.heading(col, text=str(col))
            tree.column(col, width=120)

        for row in data:
            tree.insert("", tk.END, values=row)

    # ---------- Buttons ----------
    tk.Button(buttons_frame, text="Students by Group",
              command=lambda: refresh_tree(get_students_by_group(),
                                           ["Group", "Section", "Student ID", "Last Name", "First Name"])).grid(row=0, column=0, padx=5)

    tk.Button(buttons_frame, text="Students by Section",
              command=lambda: refresh_tree(get_students_by_section(),
                                           ["Section", "Group", "Student ID", "Last Name", "First Name"])).grid(row=0, column=1, padx=5)

    tk.Button(buttons_frame, text="Instructor Timetable",
              command=lambda: refresh_tree(get_instructors_timetable(),
                                           ["Instructor ID","Last Name","First Name","Course ID","Activity","Building","Room","Date","Start","End"])).grid(row=0, column=2, padx=5)

    tk.Button(buttons_frame, text="Students Timetable",
              command=lambda: refresh_tree(get_students_timetable_by_section_group(),
                                           ["Section","Group","Student ID","Course ID","Activity","Building","Room","Date","Start","End"])).grid(row=0, column=3, padx=5)

    tk.Button(buttons_frame, text="Passed Students",
              command=lambda: refresh_tree(get_passed_students(),
                                           ["Student ID","Last Name","First Name","Average Mark"])).grid(row=0, column=4, padx=5)
