import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from crud_student import get_all_students
from crud_course_activity import get_all_course_activities

# ===============================
# Database functions
# ===============================

def add_mark(student_id, course_id, department_id, activityname, evaluationtype, markvalue):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO marks
                    (student_id, course_id, department_id, activityname, evaluationtype, markvalue)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (student_id, course_id, department_id, activityname, evaluationtype, markvalue))
            conn.commit()
        messagebox.showinfo("Success", "Mark added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def update_mark(student_id, course_id, department_id, activityname, evaluationtype, markvalue):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE marks
                    SET evaluationtype=%s, markvalue=%s
                    WHERE student_id=%s AND course_id=%s AND department_id=%s AND activityname=%s
                """, (evaluationtype, markvalue, student_id, course_id, department_id, activityname))
            conn.commit()
        messagebox.showinfo("Success", "Mark updated successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def delete_mark(student_id, course_id, department_id, activityname):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM marks
                    WHERE student_id=%s AND course_id=%s AND department_id=%s AND activityname=%s
                """, (student_id, course_id, department_id, activityname))
            conn.commit()
        messagebox.showinfo("Success", "Mark deleted successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def get_all_marks():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT m.student_id, s.last_name, m.course_id, m.department_id, m.activityname, 
                           m.evaluationtype, m.markvalue
                    FROM marks m
                    JOIN student s ON m.student_id = s.student_id
                    ORDER BY m.student_id, m.course_id, m.activityname
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

# ===============================
# Tkinter GUI
# ===============================

def marks_crud_window():
    window = tk.Toplevel()
    window.title("Marks Management")
    window.geometry("900x450")

    # Inputs
    tk.Label(window, text="Student").grid(row=0, column=0)
    student_cb = ttk.Combobox(window, state="readonly", width=30)
    student_cb.grid(row=0, column=1)

    tk.Label(window, text="Course Activity").grid(row=1, column=0)
    activity_cb = ttk.Combobox(window, state="readonly", width=30)
    activity_cb.grid(row=1, column=1)

    tk.Label(window, text="evaluationtype").grid(row=2, column=0)
    eval_entry = tk.Entry(window)
    eval_entry.grid(row=2, column=1)

    tk.Label(window, text="markvalue").grid(row=3, column=0)
    mark_entry = tk.Entry(window)
    mark_entry.grid(row=3, column=1)

    # Treeview
    columns = ("student_id","student","course_id","department_id","activityname","evaluationtype","markvalue")
    tree = ttk.Treeview(window, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.grid(row=5, column=0, columnspan=4, pady=10)

    # Load students & activities
    students = get_all_students()
    student_cb["values"] = [f"{s[0]}: {s[2]}" for s in students]

    activities = get_all_course_activities()
    activity_cb["values"] = [f"{a[0]}:{a[1]}:{a[2]}" for a in activities]

    def parse_student():
        return int(student_cb.get().split(":")[0])

    def parse_activity():
        parts = activity_cb.get().split(":")
        return int(parts[0]), int(parts[1]), parts[2]

    # Refresh
    def refresh_tree():
        tree.delete(*tree.get_children())
        for r in get_all_marks():
            tree.insert("", tk.END, values=r)

    # Select
    def on_select(event):
        item = tree.focus()
        if not item:
            return
        v = tree.item(item)["values"]
        student_cb.set(f"{v[0]}: {v[1]}")
        activity_cb.set(f"{v[2]}:{v[3]}:{v[4]}")
        eval_entry.delete(0, tk.END)
        eval_entry.insert(0, v[5])
        mark_entry.delete(0, tk.END)
        mark_entry.insert(0, v[6])

    tree.bind("<<TreeviewSelect>>", on_select)

    # Buttons
    tk.Button(window, text="Add", width=12,
              command=lambda: [add_mark(parse_student(), *parse_activity(), eval_entry.get(), float(mark_entry.get())), refresh_tree()]).grid(row=4, column=0)
    tk.Button(window, text="Update", width=12,
              command=lambda: [update_mark(parse_student(), *parse_activity(), eval_entry.get(), float(mark_entry.get())), refresh_tree()]).grid(row=4, column=1)
    tk.Button(window, text="Delete", width=12,
              command=lambda: [delete_mark(parse_student(), *parse_activity()), refresh_tree()]).grid(row=4, column=2)
    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=4, column=3)

    refresh_tree()
