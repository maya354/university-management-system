import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from crud_instructor import get_all_instructors
from crud_course_activity import get_all_course_activities
from crud_room import get_all_rooms

def teaching_assignment_window():
    window = tk.Toplevel()
    window.title("Teaching Assignment & Reservation Management")
    window.geometry("900x550")

    # ---------- Instructor ----------
    tk.Label(window, text="Instructor").grid(row=0, column=0, padx=5, pady=5)
    instructor_cb = ttk.Combobox(window, state="readonly", width=40)
    instructor_cb.grid(row=0, column=1)

    instructors = get_all_instructors()
    instructor_cb["values"] = [f"{i[0]}: {i[2]}" for i in instructors]
    if instructors:
        instructor_cb.current(0)

    # ---------- Course Activity ----------
    tk.Label(window, text="Course Activity").grid(row=1, column=0, padx=5, pady=5)
    activity_cb = ttk.Combobox(window, state="readonly", width=40)
    activity_cb.grid(row=1, column=1)

    activities = get_all_course_activities()
    activity_cb["values"] = [f"{a[0]}-{a[1]}-{a[2]}" for a in activities]
    if activities:
        activity_cb.current(0)

    # ---------- Room ----------
    tk.Label(window, text="Room").grid(row=2, column=0, padx=5, pady=5)
    room_cb = ttk.Combobox(window, state="readonly", width=40)
    room_cb.grid(row=2, column=1)

    rooms = get_all_rooms()
    room_cb["values"] = [f"{r[0]}-{r[1]}" for r in rooms]
    if rooms:
        room_cb.current(0)

    # ---------- Date & Time ----------
    tk.Label(window, text="Date (YYYY-MM-DD)").grid(row=3, column=0, padx=5, pady=5)
    date_entry = tk.Entry(window)
    date_entry.grid(row=3, column=1)

    tk.Label(window, text="Start Time (HH:MM)").grid(row=4, column=0, padx=5, pady=5)
    start_entry = tk.Entry(window)
    start_entry.grid(row=4, column=1)

    tk.Label(window, text="End Time (HH:MM)").grid(row=5, column=0, padx=5, pady=5)
    end_entry = tk.Entry(window)
    end_entry.grid(row=5, column=1)

    # ---------- Helper Functions ----------
    def parse_instructor():
        return int(instructor_cb.get().split(":")[0])

    def parse_activity():
        c, d, a = activity_cb.get().split("-")
        return int(c), int(d), a

    def parse_room():
        b, r = room_cb.get().split("-")
        return b, r

    # ---------- Treeview for Assignments ----------
    tk.Label(window, text="Current Assignments").grid(row=6, column=0, padx=5, pady=5, sticky="w")
    tree = ttk.Treeview(window, columns=("Instructor","Course","Activity","Room","Date","Start","End"), show="headings")
    tree.grid(row=7, column=0, columnspan=3, padx=5, pady=5, sticky="nsew")
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    # ---------- Load assignments from DB ----------
    def load_assignments():
        for i in tree.get_children():
            tree.delete(i)
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT instructor_id, course_id, activityname, building||'-'||roomno, reservdate, starttime, endtime 
                        FROM reservation
                    """)
                    rows = cur.fetchall()
                    for r in rows:
                        tree.insert("", "end", values=r)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    load_assignments()

    # ---------- Add Assignment ----------
    def add_assignment():
        if not date_entry.get() or not start_entry.get() or not end_entry.get():
            messagebox.showerror("Error", "Please fill in all date and time fields")
            return
        try:
            instructor_id = parse_instructor()
            course_id, dept_id, activity = parse_activity()
            building, roomno = parse_room()

            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO reservation
                        (instructor_id, course_id, department_id, activityname,
                         building, roomno, reservdate, starttime, endtime, hoursnumber)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,1)
                    """, (
                        instructor_id, course_id, dept_id, activity,
                        building, roomno,
                        date_entry.get(), start_entry.get(), end_entry.get()
                    ))
                conn.commit()

            messagebox.showinfo("Success", "Assignment added successfully")
            load_assignments()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(window, text="Add Assignment", width=20, command=add_assignment).grid(row=5, column=2, padx=5, pady=5)

    # ---------- Delete Assignment ----------
    def delete_assignment():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select an assignment to delete")
            return
        values = tree.item(selected, "values")
        instructor_id, course_id, activity, room, date, start, end = values
        building, roomno = room.split("-")
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        DELETE FROM reservation
                        WHERE instructor_id=%s AND course_id=%s AND activityname=%s
                        AND building=%s AND roomno=%s AND reservdate=%s
                        AND starttime=%s AND endtime=%s
                    """, (instructor_id, course_id, activity, building, roomno, date, start, end))
                conn.commit()
            messagebox.showinfo("Success", "Assignment deleted successfully")
            load_assignments()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(window, text="Delete Selected", width=20, command=delete_assignment).grid(row=6, column=2, padx=5, pady=5)
