import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from crud_instructor import get_all_instructors

# ===============================
# Database functions
# ===============================

def add_reservation(exam_id, instructor_id, building, roomno, starttime, endtime):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO reservation
                    (exam_id, instructor_id, building, roomno, starttime, endtime)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (exam_id, instructor_id, building, roomno, starttime, endtime))
            conn.commit()
        messagebox.showinfo("Success", "Reservation added successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def update_reservation(res_id, starttime, endtime):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE reservation
                    SET starttime=%s, endtime=%s
                    WHERE reservation_id=%s
                """, (starttime, endtime, res_id))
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
                    SELECT r.reservation_id, r.exam_id,
                           i.instructor_id, i.last_name,
                           r.building, r.roomno,
                           r.starttime, r.endtime
                    FROM reservation r
                    JOIN instructor i ON r.instructor_id = i.instructor_id
                    ORDER BY r.exam_id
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
    window.title("Exam Reservation")
    window.geometry("900x450")

    # -------- Inputs --------
    tk.Label(window, text="Exam ID").grid(row=0, column=0)
    exam_entry = tk.Entry(window)
    exam_entry.grid(row=0, column=1)

    tk.Label(window, text="Instructor").grid(row=1, column=0)
    inst_cb = ttk.Combobox(window, state="readonly", width=30)
    inst_cb.grid(row=1, column=1)

    tk.Label(window, text="Building").grid(row=2, column=0)
    building_entry = tk.Entry(window)
    building_entry.grid(row=2, column=1)

    tk.Label(window, text="Room No").grid(row=3, column=0)
    room_entry = tk.Entry(window)
    room_entry.grid(row=3, column=1)

    tk.Label(window, text="Start Time (HH:MM)").grid(row=4, column=0)
    start_entry = tk.Entry(window)
    start_entry.grid(row=4, column=1)

    tk.Label(window, text="End Time (HH:MM)").grid(row=5, column=0)
    end_entry = tk.Entry(window)
    end_entry.grid(row=5, column=1)

    # -------- Treeview --------
    columns = ("ResID", "ExamID", "InstructorID", "Instructor",
               "Building", "Room", "Start", "End")
    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    tree.grid(row=7, column=0, columnspan=4, pady=10)

    # -------- Load instructors --------
    instructors = get_all_instructors()
    inst_cb["values"] = [f"{i[0]}: {i[2]}" for i in instructors]

    def parse_instructor():
        return int(inst_cb.get().split(":")[0])

    # -------- Refresh --------
    def refresh_tree():
        tree.delete(*tree.get_children())
        for r in get_all_reservations():
            tree.insert("", tk.END, values=r)

    # -------- Select --------
    def on_select(event):
        item = tree.focus()
        if not item:
            return
        v = tree.item(item)["values"]

        exam_entry.delete(0, tk.END)
        exam_entry.insert(0, v[1])

        inst_cb.set(f"{v[2]}: {v[3]}")

        building_entry.delete(0, tk.END)
        building_entry.insert(0, v[4])

        room_entry.delete(0, tk.END)
        room_entry.insert(0, v[5])

        start_entry.delete(0, tk.END)
        start_entry.insert(0, v[6])

        end_entry.delete(0, tk.END)
        end_entry.insert(0, v[7])

    tree.bind("<<TreeviewSelect>>", on_select)

    # -------- Buttons --------
    tk.Button(window, text="Add", width=12, command=lambda: (
        add_reservation(
            int(exam_entry.get()),
            parse_instructor(),
            building_entry.get(),
            room_entry.get(),
            start_entry.get(),
            end_entry.get()
        ),
        refresh_tree()
    )).grid(row=6, column=0)

    tk.Button(window, text="Update", width=12, command=lambda: (
        update_reservation(
            tree.item(tree.focus())["values"][0],
            start_entry.get(),
            end_entry.get()
        ),
        refresh_tree()
    )).grid(row=6, column=1)

    tk.Button(window, text="Delete", width=12, command=lambda: (
        delete_reservation(
            tree.item(tree.focus())["values"][0]
        ),
        refresh_tree()
    )).grid(row=6, column=2)

    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=6, column=3)

    refresh_tree()
