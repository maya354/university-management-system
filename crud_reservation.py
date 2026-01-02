import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

# ===============================
# Database functions
# ===============================

def get_courses_activities():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT course_id, department_id, activityname
                    FROM courseactivity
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

def get_instructors():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT instructor_id, last_name, first_name FROM instructor ORDER BY instructor_id")
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

def add_reservation(building, roomno, course_id, department_id, activityname,
                    instructor_id, reservdate, starttime, endtime, hoursnumber):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO reservation(building, roomno, course_id, department_id, activityname,
                                            instructor_id, reservdate, starttime, endtime, hoursnumber)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (building, roomno, course_id, department_id, activityname,
                      instructor_id, reservdate, starttime, endtime, hoursnumber))
            conn.commit()
        messagebox.showinfo("Success", "Reservation added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def update_reservation(res_id, reservdate, starttime, endtime, hoursnumber, building, roomno, course_id, department_id, activityname, instructor_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE reservation
                    SET building=%s, roomno=%s, course_id=%s, department_id=%s, activityname=%s,
                        instructor_id=%s, reservdate=%s, starttime=%s, endtime=%s, hoursnumber=%s
                    WHERE reservation_id=%s
                """, (building, roomno, course_id, department_id, activityname,
                      instructor_id, reservdate, starttime, endtime, hoursnumber, res_id))
            conn.commit()
        messagebox.showinfo("Success", "Reservation updated successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def delete_reservation(res_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM reservation WHERE reservation_id=%s", (res_id,))
            conn.commit()
        messagebox.showinfo("Success", "Reservation deleted successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def get_all_reservations():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT reservation_id, building, roomno, course_id, department_id, activityname,
                           instructor_id, reservdate, starttime, endtime, hoursnumber
                    FROM reservation
                    ORDER BY reservdate
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []

# ===============================
# Tkinter GUI
# ===============================

def reservation_crud_window():
    window = tk.Toplevel()
    window.title("Reservation Management")
    window.geometry("1000x550")

    # -------- Inputs --------
    tk.Label(window, text="Building").grid(row=0, column=0)
    building_cb = ttk.Combobox(window, state="readonly", width=10)
    building_cb.grid(row=0, column=1)

    tk.Label(window, text="Room No").grid(row=1, column=0)
    room_cb = ttk.Combobox(window, state="readonly", width=10)
    room_cb.grid(row=1, column=1)

    tk.Label(window, text="Course | Activity").grid(row=2, column=0)
    course_cb = ttk.Combobox(window, state="readonly", width=30)
    course_cb.grid(row=2, column=1)

    tk.Label(window, text="Instructor").grid(row=3, column=0)
    instructor_cb = ttk.Combobox(window, state="readonly", width=30)
    instructor_cb.grid(row=3, column=1)

    tk.Label(window, text="Reservation Date (YYYY-MM-DD)").grid(row=4, column=0)
    date_entry = tk.Entry(window)
    date_entry.grid(row=4, column=1)

    tk.Label(window, text="Start Time (HH:MM)").grid(row=5, column=0)
    start_entry = tk.Entry(window)
    start_entry.grid(row=5, column=1)

    tk.Label(window, text="End Time (HH:MM)").grid(row=6, column=0)
    end_entry = tk.Entry(window)
    end_entry.grid(row=6, column=1)

    tk.Label(window, text="Hours Number").grid(row=7, column=0)
    hours_entry = tk.Entry(window)
    hours_entry.grid(row=7, column=1)

    # -------- Treeview --------
    columns = ("ID", "Building", "Room", "Course", "Dept", "Activity", "Instructor",
               "Date", "Start", "End", "Hours")
    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=90)

    tree.grid(row=9, column=0, columnspan=4, pady=10)

    # -------- Load dropdowns --------
    rooms = get_rooms()
    building_cb["values"] = sorted(list({r[0] for r in rooms}))
    room_cb["values"] = sorted(list({r[1] for r in rooms}))

    courses = get_courses_activities()
    course_cb["values"] = [f"{c[0]} | {c[1]} | {c[2]}" for c in courses]

    instructors = get_instructors()
    instructor_cb["values"] = [f"{i[0]}: {i[1]} {i[2]}" for i in instructors]

    # -------- Parse dropdowns --------
    def parse_course():
        val = course_cb.get()
        if "|" not in val:
            messagebox.showerror("Error", "Select a valid course")
            return None, None, None
        course_id, dept_id, activity = val.split("|")
        return int(course_id.strip()), int(dept_id.strip()), activity.strip()

    def parse_instructor():
        return int(instructor_cb.get().split(":")[0])

    # -------- Refresh Treeview --------
    def refresh_tree():
        tree.delete(*tree.get_children())
        for r in get_all_reservations():
            tree.insert("", tk.END, values=r)

    # -------- Select row --------
    def on_select(event):
        item = tree.focus()
        if not item:
            return
        v = tree.item(item)["values"]
        building_cb.set(v[1])
        room_cb.set(v[2])
        course_cb.set(f"{v[3]} | {v[4]} | {v[5]}")
        instructor_cb.set(f"{v[6]}: ???")  # optionally fetch name if needed
        date_entry.delete(0, tk.END)
        date_entry.insert(0, v[7])
        start_entry.delete(0, tk.END)
        start_entry.insert(0, v[8])
        end_entry.delete(0, tk.END)
        end_entry.insert(0, v[9])
        hours_entry.delete(0, tk.END)
        hours_entry.insert(0, v[10])

    tree.bind("<<TreeviewSelect>>", on_select)

    # -------- Buttons --------
    tk.Button(window, text="Add", width=12, command=lambda: (
        add_reservation(building_cb.get(), room_cb.get(), *parse_course(),
                        parse_instructor(), date_entry.get(), start_entry.get(),
                        end_entry.get(), int(hours_entry.get())),
        refresh_tree()
    )).grid(row=8, column=0)

    tk.Button(window, text="Update", width=12, command=lambda: (
        update_reservation(tree.item(tree.focus())["values"][0], date_entry.get(),
                           start_entry.get(), end_entry.get(), int(hours_entry.get()),
                           building_cb.get(), room_cb.get(), *parse_course(),
                           parse_instructor()),
        refresh_tree()
    )).grid(row=8, column=1)

    tk.Button(window, text="Delete", width=12, command=lambda: (
        delete_reservation(tree.item(tree.focus())["values"][0]),
        refresh_tree()
    )).grid(row=8, column=2)

    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=8, column=3)

    refresh_tree()
