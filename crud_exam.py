import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

# ===============================
# Database functions
# ===============================

def get_course_ids_only():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT course_id, department_id
                    FROM Course
                    ORDER BY course_id
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def get_rooms():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT building, roomno FROM Room ORDER BY building, roomno")
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def add_exam(course_id, department_id, exam_date, duration, building, roomno):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO Exam(course_id, department_id, examdate, durationhours, building, roomno)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (course_id, department_id, exam_date, duration, building, roomno))
            conn.commit()
        messagebox.showinfo("Success", "Exam added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def update_exam(exam_id, exam_date, duration, building, roomno):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE Exam
                    SET examdate=%s, durationhours=%s, building=%s, roomno=%s
                    WHERE exam_id=%s
                """, (exam_date, duration, building, roomno, exam_id))
            conn.commit()
        messagebox.showinfo("Success", "Exam updated successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def delete_exam(exam_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM Exam WHERE exam_id=%s", (exam_id,))
            conn.commit()
        messagebox.showinfo("Success", "Exam deleted successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def get_all_exams():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT exam_id, course_id, department_id, examdate, durationhours, building, roomno
                    FROM Exam
                    ORDER BY examdate
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

# ===============================
# Tkinter GUI
# ===============================

def exam_crud_window():
    window = tk.Toplevel()
    window.title("Exam Management")
    window.geometry("900x500")

    # -------- Inputs --------
    tk.Label(window, text="Course (course_id | department_id)").grid(row=0, column=0)
    course_cb = ttk.Combobox(window, state="readonly", width=30)
    course_cb.grid(row=0, column=1)

    tk.Label(window, text="Exam Date (YYYY-MM-DD)").grid(row=1, column=0)
    date_entry = tk.Entry(window)
    date_entry.grid(row=1, column=1)

    tk.Label(window, text="Duration (hours)").grid(row=2, column=0)
    duration_entry = tk.Entry(window)
    duration_entry.grid(row=2, column=1)

    tk.Label(window, text="Building").grid(row=3, column=0)
    building_cb = ttk.Combobox(window, state="readonly", width=10)
    building_cb.grid(row=3, column=1)

    tk.Label(window, text="Room No").grid(row=4, column=0)
    room_cb = ttk.Combobox(window, state="readonly", width=10)
    room_cb.grid(row=4, column=1)

    # -------- Treeview --------
    columns = ("ExamID", "CourseID", "DeptID", "Date", "Duration", "Building", "Room")
    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    tree.grid(row=6, column=0, columnspan=4, pady=10)

    # -------- Load IDs ONLY --------
    course_cb["values"] = [
        f"{c[0]} | {c[1]}" for c in get_course_ids_only()
    ]

    # -------- Load Rooms --------
    rooms = get_rooms()
    building_cb["values"] = sorted(list({r[0] for r in rooms}))
    room_cb["values"] = sorted(list({r[1] for r in rooms}))

    def parse_course():
        value = course_cb.get()
        if "|" not in value:
            messagebox.showerror("Error", "Please select a valid course")
            return None, None
        course_id, dept_id = value.split("|")
        return int(course_id.strip()), int(dept_id.strip())

    # -------- Refresh Treeview --------
    def refresh_tree():
        tree.delete(*tree.get_children())
        for row in get_all_exams():
            tree.insert("", tk.END, values=row)

    # -------- Select Row --------
    def on_select(event):
        item = tree.focus()
        if not item:
            return
        values = tree.item(item)["values"]
        course_cb.set(f"{values[1]} | {values[2]}")
        date_entry.delete(0, tk.END)
        date_entry.insert(0, values[3])
        duration_entry.delete(0, tk.END)
        duration_entry.insert(0, values[4])
        building_cb.set(values[5])
        room_cb.set(values[6])

    tree.bind("<<TreeviewSelect>>", on_select)

    # -------- Buttons --------
    tk.Button(window, text="Add", width=12, command=lambda: (
        add_exam(*parse_course(), date_entry.get(), int(duration_entry.get()),
                 building_cb.get(), room_cb.get()),
        refresh_tree()
    )).grid(row=5, column=0)

    tk.Button(window, text="Update", width=12, command=lambda: (
        update_exam(tree.item(tree.focus())["values"][0],
                    date_entry.get(),
                    int(duration_entry.get()),
                    building_cb.get(),
                    room_cb.get()),
        refresh_tree()
    )).grid(row=5, column=1)

    tk.Button(window, text="Delete", width=12, command=lambda: (
        delete_exam(tree.item(tree.focus())["values"][0]),
        refresh_tree()
    )).grid(row=5, column=2)

    tk.Button(window, text="Refresh", width=12,
              command=refresh_tree).grid(row=5, column=3)

    refresh_tree()

