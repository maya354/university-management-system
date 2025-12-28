import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

# ===============================
# Database functions
# ===============================

def add_student(student_id, first_name, last_name, dob, group, section):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO student
                    (student_id, first_name, last_name, dob, "group", section)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (student_id, first_name, last_name, dob, group, section))
            conn.commit()
        messagebox.showinfo("Success", "Student added successfully!")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def update_student(student_id, first_name, last_name, dob, group, section):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE student
                    SET first_name=%s,
                        last_name=%s,
                        dob=%s,
                        "group"=%s,
                        section=%s
                    WHERE student_id=%s
                """, (first_name, last_name, dob, group, section, student_id))
            conn.commit()
        messagebox.showinfo("Success", "Student updated successfully!")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def delete_student(student_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM student WHERE student_id=%s", (student_id,))
            conn.commit()
        messagebox.showinfo("Success", "Student deleted successfully!")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def get_all_students():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT student_id, first_name, last_name, dob, "group", section
                    FROM student
                    ORDER BY student_id
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return []


# ===============================
# Tkinter GUI
# ===============================

def student_crud_window():
    window = tk.Toplevel()
    window.title("Student Management")
    window.geometry("900x500")

    # -------- Inputs --------
    tk.Label(window, text="Student ID").grid(row=0, column=0)
    id_entry = tk.Entry(window)
    id_entry.grid(row=0, column=1)

    tk.Label(window, text="First Name").grid(row=1, column=0)
    first_entry = tk.Entry(window)
    first_entry.grid(row=1, column=1)

    tk.Label(window, text="Last Name").grid(row=2, column=0)
    last_entry = tk.Entry(window)
    last_entry.grid(row=2, column=1)

    tk.Label(window, text="Date of Birth (YYYY-MM-DD)").grid(row=3, column=0)
    dob_entry = tk.Entry(window)
    dob_entry.grid(row=3, column=1)

    tk.Label(window, text="Group").grid(row=4, column=0)
    group_entry = tk.Entry(window)
    group_entry.grid(row=4, column=1)

    tk.Label(window, text="Section").grid(row=5, column=0)
    section_entry = tk.Entry(window)
    section_entry.grid(row=5, column=1)

    # -------- Treeview --------
    columns = ("ID", "First", "Last", "DOB", "Group", "Section")
    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=130)

    tree.grid(row=7, column=0, columnspan=6, pady=10)

    # -------- Refresh --------
    def refresh_tree():
        tree.delete(*tree.get_children())
        for s in get_all_students():
            tree.insert("", tk.END, values=s)

    # -------- Select --------
    def on_select(event):
        item = tree.focus()
        if not item:
            return
        v = tree.item(item)["values"]

        id_entry.delete(0, tk.END)
        id_entry.insert(0, v[0])

        first_entry.delete(0, tk.END)
        first_entry.insert(0, v[1])

        last_entry.delete(0, tk.END)
        last_entry.insert(0, v[2])

        dob_entry.delete(0, tk.END)
        dob_entry.insert(0, v[3])

        group_entry.delete(0, tk.END)
        group_entry.insert(0, v[4])

        section_entry.delete(0, tk.END)
        section_entry.insert(0, v[5])

    tree.bind("<<TreeviewSelect>>", on_select)

    # -------- Buttons --------
    tk.Button(window, text="Add", width=12,
              command=lambda: [
                  add_student(
                      id_entry.get(),
                      first_entry.get(),
                      last_entry.get(),
                      dob_entry.get(),
                      group_entry.get(),
                      section_entry.get()
                  ),
                  refresh_tree()
              ]).grid(row=6, column=0)

    tk.Button(window, text="Update", width=12,
              command=lambda: [
                  update_student(
                      id_entry.get(),
                      first_entry.get(),
                      last_entry.get(),
                      dob_entry.get(),
                      group_entry.get(),
                      section_entry.get()
                  ),
                  refresh_tree()
              ]).grid(row=6, column=1)

    tk.Button(window, text="Delete", width=12,
              command=lambda: [
                  delete_student(id_entry.get()),
                  refresh_tree()
              ]).grid(row=6, column=2)

    tk.Button(window, text="Refresh", width=12,
              command=refresh_tree).grid(row=6, column=3)

    refresh_tree()
