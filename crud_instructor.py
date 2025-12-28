import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from crud_department import get_all_departments  # لإحضار قائمة الأقسام

# ===============================
# Database functions
# ===============================

def add_instructor(instructor_id, department_id, last_name, first_name, rank, phone=None, fax=None, email=None):
    """Add a new instructor."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO instructor(instructor_id, department_id, last_name, first_name, rank, phone, fax, email)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (instructor_id, department_id, last_name, first_name, rank, phone, fax, email))
            conn.commit()
        messagebox.showinfo("Success", "Instructor added successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def update_instructor(instructor_id, department_id, last_name, first_name, rank, phone=None, fax=None, email=None):
    """Update an existing instructor."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE instructor
                    SET department_id=%s, last_name=%s, first_name=%s, rank=%s, phone=%s, fax=%s, email=%s
                    WHERE InstructorID=%s
                """, (department_id, last_name, first_name, rank, phone, fax, email, instructor_id))
            conn.commit()
        messagebox.showinfo("Success", "Instructor updated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def delete_instructor(instructor_id):
    """Delete an instructor."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM instructor WHERE instructor_id=%s", (instructor_id,))
            conn.commit()
        messagebox.showinfo("Success", "Instructor deleted successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def get_all_instructors():
    """Retrieve all instructors with department info."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT i.instructor_id, i.department_id, i.last_name, i.first_name, i.rank, i.phone, i.fax, i.email, d.Name
                    FROM instructor i
                    JOIN Department d ON i.department_id = d.department_id
                    ORDER BY i.instructor_id
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
        return []

# ===============================
# Tkinter GUI
# ===============================

def instructor_crud_window():
    window = tk.Toplevel()
    window.title("Instructor Management")
    window.geometry("900x500")

    # --- Input fields ---
    tk.Label(window, text="Instructor ID").grid(row=0, column=0, padx=5, pady=5)
    id_entry = tk.Entry(window)
    id_entry.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(window, text="Department").grid(row=1, column=0, padx=5, pady=5)
    dept_cb = ttk.Combobox(window, state="readonly")
    dept_cb.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(window, text="Last Name").grid(row=2, column=0, padx=5, pady=5)
    last_entry = tk.Entry(window)
    last_entry.grid(row=2, column=1, padx=5, pady=5)

    tk.Label(window, text="First Name").grid(row=3, column=0, padx=5, pady=5)
    first_entry = tk.Entry(window)
    first_entry.grid(row=3, column=1, padx=5, pady=5)

    tk.Label(window, text="Rank").grid(row=4, column=0, padx=5, pady=5)
    rank_cb = ttk.Combobox(window, values=['Substitute','MCB','MCA','PROF'], state="readonly")
    rank_cb.grid(row=4, column=1, padx=5, pady=5)

    tk.Label(window, text="Phone").grid(row=0, column=2, padx=5, pady=5)
    phone_entry = tk.Entry(window)
    phone_entry.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(window, text="Fax").grid(row=1, column=2, padx=5, pady=5)
    fax_entry = tk.Entry(window)
    fax_entry.grid(row=1, column=3, padx=5, pady=5)

    tk.Label(window, text="Email").grid(row=2, column=2, padx=5, pady=5)
    email_entry = tk.Entry(window)
    email_entry.grid(row=2, column=3, padx=5, pady=5)

    # --- Treeview ---
    columns = ("ID", "DeptID", "LastName", "FirstName", "Rank", "Phone", "Fax", "Email", "DeptName")
    tree = ttk.Treeview(window, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)
    tree.grid(row=6, column=0, columnspan=4, padx=10, pady=10)

    # --- Load departments ---
    dept_list = get_all_departments()  # [(DepartmentID, Name), ...]
    dept_cb["values"] = [f"{d[0]}: {d[1]}" for d in dept_list]

    # --- Refresh Treeview ---
    def refresh_tree():
        for row in tree.get_children():
            tree.delete(row)
        for ins in get_all_instructors():
            tree.insert("", tk.END, values=ins)

    # --- Populate input fields on Treeview select ---
    def on_tree_select(event):
        selected = tree.focus()
        if selected:
            values = tree.item(selected, 'values')
            id_entry.delete(0, tk.END)
            id_entry.insert(0, values[0])
            dept_cb.set(f"{values[1]}: {values[8]}")
            last_entry.delete(0, tk.END)
            last_entry.insert(0, values[2])
            first_entry.delete(0, tk.END)
            first_entry.insert(0, values[3])
            rank_cb.set(values[4])
            phone_entry.delete(0, tk.END)
            phone_entry.insert(0, values[5] if values[5] else "")
            fax_entry.delete(0, tk.END)
            fax_entry.insert(0, values[6] if values[6] else "")
            email_entry.delete(0, tk.END)
            email_entry.insert(0, values[7] if values[7] else "")

    tree.bind("<<TreeviewSelect>>", on_tree_select)

    # --- Helper to parse DepartmentID ---
    def parse_dept(cb_value):
        return int(cb_value.split(':')[0])

    # --- Buttons ---
    tk.Button(window, text="Add", width=12,
              command=lambda: [
                  add_instructor(
                      int(id_entry.get()),
                      parse_dept(dept_cb.get()),
                      last_entry.get(),
                      first_entry.get(),
                      rank_cb.get(),
                      phone_entry.get() or None,
                      fax_entry.get() or None,
                      email_entry.get() or None
                  ),
                  refresh_tree()
              ]).grid(row=5, column=0, pady=5)

    tk.Button(window, text="Update", width=12,
              command=lambda: [
                  update_instructor(
                      int(id_entry.get()),
                      parse_dept(dept_cb.get()),
                      last_entry.get(),
                      first_entry.get(),
                      rank_cb.get(),
                      phone_entry.get() or None,
                      fax_entry.get() or None,
                      email_entry.get() or None
                  ),
                  refresh_tree()
              ]).grid(row=5, column=1, pady=5)

    tk.Button(window, text="Delete", width=12,
              command=lambda: [
                  delete_instructor(int(id_entry.get())),
                  refresh_tree()
              ]).grid(row=5, column=2, pady=5)

    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=5, column=3, pady=5)

    refresh_tree()
