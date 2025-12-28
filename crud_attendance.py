import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from crud_student import get_all_students
from crud_course_activity import get_all_course_activities  # تعديل الاستيراد

def add_attendance(student_id, course_id, department_id, activity_name, att_date, present):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO Attendance
                    (student_id, course_id, Department_id, ActivityName, AttDate, Present)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (student_id, course_id, department_id, activity_name, att_date, present))
            conn.commit()
        messagebox.showinfo("Success", "Attendance added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def update_attendance(student_id, course_id, department_id, activity_name, att_date, present):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE Attendance
                    SET Present=%s
                    WHERE student_id=%s AND course_id=%s AND Department_id=%s AND ActivityName=%s AND AttDate=%s
                """, (present, student_id, course_id, department_id, activity_name, att_date))
            conn.commit()
        messagebox.showinfo("Success", "Attendance updated successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def delete_attendance(student_id, course_id, department_id, activity_name, att_date):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM Attendance
                    WHERE student_id=%s AND course_id=%s AND Department_id=%s AND ActivityName=%s AND AttDate=%s
                """, (student_id, course_id, department_id, activity_name, att_date))
            conn.commit()
        messagebox.showinfo("Success", "Attendance deleted successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def get_all_attendance():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT a.student_id, s.last_name, a.course_id, a.Department_id,
                           a.ActivityName, a.AttDate, a.Present
                    FROM Attendance a
                    JOIN Student s ON a.student_id = s.student_id
                    ORDER BY a.AttDate DESC
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def attendance_crud_window():
    window = tk.Toplevel()
    window.title("Attendance Management")
    window.geometry("950x500")

    tk.Label(window, text="Student").grid(row=0, column=0)
    student_cb = ttk.Combobox(window, state="readonly", width=30)
    student_cb.grid(row=0, column=1)

    tk.Label(window, text="Course Activity").grid(row=1, column=0)
    activity_cb = ttk.Combobox(window, state="readonly", width=30)
    activity_cb.grid(row=1, column=1)

    tk.Label(window, text="Date (YYYY-MM-DD)").grid(row=2, column=0)
    date_entry = tk.Entry(window)
    date_entry.grid(row=2, column=1)

    tk.Label(window, text="Present").grid(row=3, column=0)
    present_var = tk.BooleanVar()
    present_cb = ttk.Checkbutton(window, variable=present_var)
    present_cb.grid(row=3, column=1)

    columns = ("StudentID", "Student", "CourseID", "DeptID", "Activity", "Date", "Present")
    tree = ttk.Treeview(window, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.grid(row=5, column=0, columnspan=4, pady=10)

    students = get_all_students()
    student_cb["values"] = [f"{s[0]}: {s[2]}" for s in students]

    activities = get_all_course_activities()
    activity_cb["values"] = [f"{a[0]}:{a[1]}:{a[2]}" for a in activities]

    def parse_student():
        return int(student_cb.get().split(":")[0])

    def parse_activity():
        parts = activity_cb.get().split(":")
        return int(parts[0]), int(parts[1]), parts[2]

    def refresh_tree():
        tree.delete(*tree.get_children())
        for r in get_all_attendance():
            tree.insert("", tk.END, values=r)

    def on_select(event):
        item = tree.focus()
        if not item:
            return
        v = tree.item(item)["values"]
        student_cb.set(f"{v[0]}: {v[1]}")
        activity_cb.set(f"{v[2]}:{v[3]}:{v[4]}")
        date_entry.delete(0, tk.END)
        date_entry.insert(0, str(v[5]))
        present_var.set(v[6])

    tree.bind("<<TreeviewSelect>>", on_select)

    tk.Button(window, text="Add", width=12,
              command=lambda: [add_attendance(parse_student(), *parse_activity(), date_entry.get(), present_var.get()), refresh_tree()]).grid(row=4, column=0)
    tk.Button(window, text="Update", width=12,
              command=lambda: [update_attendance(parse_student(), *parse_activity(), date_entry.get(), present_var.get()), refresh_tree()]).grid(row=4, column=1)
    tk.Button(window, text="Delete", width=12,
              command=lambda: [delete_attendance(parse_student(), *parse_activity(), date_entry.get()), refresh_tree()]).grid(row=4, column=2)
    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=4, column=3)

    refresh_tree()
