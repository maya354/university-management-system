import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


# ======================================================
# ---------------- DATABASE FUNCTIONS ------------------
# ======================================================

def get_all_courses():
    """Get all courses with their department"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT course_id, department_id, name
                FROM course
                ORDER BY course_id
            """)
            return cur.fetchall()


def add_course_activity(course_id, department_id, activityname, hours):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO courseactivity
                    (course_id, department_id, activityname, hours)
                    VALUES (%s, %s, %s, %s)
                """, (course_id, department_id, activityname, hours))
            conn.commit()
        messagebox.showinfo("Success", "Activity added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def update_course_activity(course_id, department_id, activityname, hours):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE courseactivity
                    SET hours = %s
                    WHERE course_id = %s
                      AND department_id = %s
                      AND activityname = %s
                """, (hours, course_id, department_id, activityname))
            conn.commit()
        messagebox.showinfo("Success", "Activity updated successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def delete_course_activity(course_id, department_id, activityname):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM courseactivity
                    WHERE course_id = %s
                      AND department_id = %s
                      AND activityname = %s
                """, (course_id, department_id, activityname))
            conn.commit()
        messagebox.showinfo("Success", "Activity deleted successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def get_all_course_activities():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT ca.course_id,
                       ca.department_id,
                       ca.activityname,
                       ca.hours,
                       c.name
                FROM courseactivity ca
                JOIN course c
                  ON ca.course_id = c.course_id
                 AND ca.department_id = c.department_id
                ORDER BY ca.course_id, ca.activityname
            """)
            return cur.fetchall()


# ======================================================
# ---------------- GUI WINDOW --------------------------
# ======================================================

def course_activity_crud_window():
    window = tk.Toplevel()
    window.title("Course Activity Management")
    window.geometry("850x500")

    # ------------------- INPUTS -------------------

    tk.Label(window, text="Course").grid(row=0, column=0, padx=5, pady=5)
    course_cb = ttk.Combobox(window, width=45, state="readonly")
    course_cb.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(window, text="Activity").grid(row=1, column=0, padx=5, pady=5)
    activity_cb = ttk.Combobox(
        window,
        values=["Lecture", "TD", "TP"],
        state="readonly"
    )
    activity_cb.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(window, text="Hours").grid(row=2, column=0, padx=5, pady=5)
    hours_entry = tk.Entry(window)
    hours_entry.grid(row=2, column=1, padx=5, pady=5)

    # ------------------- TREEVIEW -------------------

    columns = ("CourseID", "DeptID", "Activity", "Hours", "CourseName")
    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)

    tree.grid(row=4, column=0, columnspan=4, padx=10, pady=10)

    # ------------------- LOAD COURSES -------------------

    courses = get_all_courses()
    course_cb["values"] = [
        f"{c[0]} | Dept {c[1]} | {c[2]}" for c in courses
    ]

    def parse_course():
        value = course_cb.get()
        if not value:
            raise ValueError("Select a course")
        parts = value.split("|")
        course_id = int(parts[0].strip())
        department_id = int(parts[1].replace("Dept", "").strip())
        return course_id, department_id

    # ------------------- REFRESH -------------------

    def refresh_tree():
        tree.delete(*tree.get_children())
        for row in get_all_course_activities():
            tree.insert("", tk.END, values=row)

    # ------------------- SELECT -------------------

    def on_select(event):
        selected = tree.focus()
        if not selected:
            return
        values = tree.item(selected, "values")
        course_cb.set(f"{values[0]} | Dept {values[1]} | {values[4]}")
        activity_cb.set(values[2])
        hours_entry.delete(0, tk.END)
        hours_entry.insert(0, values[3])

    tree.bind("<<TreeviewSelect>>", on_select)

    # ------------------- BUTTONS -------------------

    tk.Button(
        window, text="Add", width=12,
        command=lambda: [
            add_course_activity(
                *parse_course(),
                activity_cb.get(),
                int(hours_entry.get())
            ),
            refresh_tree()
        ]
    ).grid(row=3, column=0, pady=5)

    tk.Button(
        window, text="Update", width=12,
        command=lambda: [
            update_course_activity(
                *parse_course(),
                activity_cb.get(),
                int(hours_entry.get())
            ),
            refresh_tree()
        ]
    ).grid(row=3, column=1, pady=5)

    tk.Button(
        window, text="Delete", width=12,
        command=lambda: [
            delete_course_activity(
                *parse_course(),
                activity_cb.get()
            ),
            refresh_tree()
        ]
    ).grid(row=3, column=2, pady=5)

    tk.Button(
        window, text="Refresh", width=12,
        command=refresh_tree
    ).grid(row=3, column=3, pady=5)

    refresh_tree()
