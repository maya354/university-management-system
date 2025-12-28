import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection  # your database connection file

# ===============================
# Database functions
# ===============================

def add_department(department_id, name):
    """Add a new department to the database."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO Department (department_id, name)
                    VALUES (%s, %s)
                """, (department_id, name))
            conn.commit()
        messagebox.showinfo("Success", "Department added successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def update_department(department_id, name):
    """Update an existing department's name."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE Department
                    SET name=%s
                    WHERE department_id=%s
                """, (name, department_id))
            conn.commit()
        messagebox.showinfo("Success", "Department updated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def delete_department(department_id):
    """Delete a department from the database."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM Department WHERE department_id=%s", (department_id,))
            conn.commit()
        messagebox.showinfo("Success", "Department deleted successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def get_all_departments():
    """Retrieve all departments from the database."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT department_id, name FROM Department ORDER BY department_id")
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
        return []

# ===============================
# Tkinter GUI
# ===============================

def department_crud_window():
    """Open a window to manage Department CRUD operations."""
    window = tk.Toplevel()
    window.title("Department Management")
    window.geometry("600x400")

    # --- Input fields ---
    tk.Label(window, text="Department ID").grid(row=0, column=0, padx=5, pady=5)
    id_entry = tk.Entry(window)
    id_entry.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(window, text="Department Name").grid(row=1, column=0, padx=5, pady=5)
    name_entry = tk.Entry(window)
    name_entry.grid(row=1, column=1, padx=5, pady=5)

    # --- Treeview to display departments ---
    tree = ttk.Treeview(window, columns=("ID", "Name"), show="headings")
    tree.heading("ID", text="Department ID")
    tree.heading("Name", text="Department Name")
    tree.column("ID", width=100)
    tree.column("Name", width=200)
    tree.grid(row=3, column=0, columnspan=4, padx=10, pady=10)

    # Function to refresh treeview
    def refresh_tree():
        for row in tree.get_children():
            tree.delete(row)
        for dept in get_all_departments():
            tree.insert("", tk.END, values=dept)

    # Function to populate entry fields when selecting a row
    def on_tree_select(event):
        selected = tree.focus()
        if selected:
            values = tree.item(selected, 'values')
            id_entry.delete(0, tk.END)
            id_entry.insert(0, values[0])
            name_entry.delete(0, tk.END)
            name_entry.insert(0, values[1])

    tree.bind("<<TreeviewSelect>>", on_tree_select)

    # --- Buttons ---
    tk.Button(window, text="Add", width=12,
              command=lambda: [add_department(id_entry.get(), name_entry.get()), refresh_tree()]).grid(row=2, column=0, pady=5)
    tk.Button(window, text="Update", width=12,
              command=lambda: [update_department(id_entry.get(), name_entry.get()), refresh_tree()]).grid(row=2, column=1, pady=5)
    tk.Button(window, text="Delete", width=12,
              command=lambda: [delete_department(id_entry.get()), refresh_tree()]).grid(row=2, column=2, pady=5)
    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=2, column=3, pady=5)

    refresh_tree()  # Load data when window opens
