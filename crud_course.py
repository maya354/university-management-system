import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

# ===============================
# Database functions
# ===============================

def get_departments():
    """Retrieve all departments for the dropdown."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT department_id, name FROM Department ORDER BY name")
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", f"Could not load departments: {e}")
        return []

def add_course(department_id, name, description):
    """Add a new course."""
    try:
        with get_connection() as conn:
            #we don't do add course_id since in sql serial
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO Course (department_id, name, description)
                    VALUES (%s, %s, %s)
                """, (department_id, name, description))
            conn.commit()
        messagebox.showinfo("Success", "Course added successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def update_course(course_id, department_id, name, description):
    """Update an existing course."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE Course
                    SET department_id=%s, name=%s, description=%s
                    WHERE course_id=%s
                """, (department_id, name, description, course_id))
            conn.commit()
        messagebox.showinfo("Success", "Course updated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def delete_course(course_id):
    """Delete a course."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM Course WHERE course_id=%s", (course_id,))
            conn.commit()
        messagebox.showinfo("Success", "Course deleted successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def get_all_courses():
    """Retrieve all courses with department info."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT c.course_id, c.name, c.description, d.name AS department_name, c.department_id
                    FROM Course c
                    JOIN Department d ON c.department_id = d.department_id
                    ORDER BY c.course_id
                """)
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
        return []

# ===============================
# Tkinter GUI
# ===============================

def course_crud_window():
    window = tk.Toplevel()
    window.title("Course Management")
    window.geometry("800x500")

    # --- Input fields ---
    tk.Label(window, text="Course ID").grid(row=0, column=0, padx=5, pady=5)
    course_id_entry = tk.Entry(window)
    course_id_entry.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(window, text="Course Name").grid(row=1, column=0, padx=5, pady=5)
    name_entry = tk.Entry(window)
    name_entry.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(window, text="Description").grid(row=2, column=0, padx=5, pady=5)
    description_entry = tk.Entry(window, width=50)
    description_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5)

    tk.Label(window, text="Department").grid(row=3, column=0, padx=5, pady=5)
    department_cb = ttk.Combobox(window, state="readonly")
    department_cb.grid(row=3, column=1, padx=5, pady=5)

    # --- Treeview to display courses ---
    columns = ("CourseID", "Name", "Description", "Department", "DepartmentID")
    tree = ttk.Treeview(window, columns=columns, show="headings")
    for col in columns[:-1]:  # Hide DepartmentID from view
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.grid(row=5, column=0, columnspan=5, padx=10, pady=10)

    # Load departments into combobox
    dept_list = get_departments()
    department_cb["values"] = [f"{d[0]} - {d[1]}" for d in dept_list]

    # Refresh Treeview
    def refresh_tree():
        for row in tree.get_children():
            tree.delete(row)
        for course in get_all_courses():
            tree.insert("", tk.END, values=course)

    # Populate entry fields on Treeview selection
    def on_tree_select(event):
        selected = tree.focus()
        if selected:
            values = tree.item(selected, 'values')
            course_id_entry.delete(0, tk.END)
            course_id_entry.insert(0, values[0])
            name_entry.delete(0, tk.END)
            name_entry.insert(0, values[1])
            description_entry.delete(0, tk.END)
            description_entry.insert(0, values[2])
            # Set department combobox
            department_cb.set(f"{values[4]} - {values[3]}")  # DepartmentID - DepartmentName

    tree.bind("<<TreeviewSelect>>", on_tree_select)

    # --- Buttons ---
    tk.Button(window, text="Add", width=12,
              command=lambda: [
                  add_course(
                      int(department_cb.get().split(" - ")[0]),
                      name_entry.get(),
                      description_entry.get()
                  ),
                  refresh_tree()
              ]).grid(row=4, column=0, pady=5)

    tk.Button(window, text="Update", width=12,
              command=lambda: [
                  update_course(
                      course_id_entry.get(),
                      int(department_cb.get().split(" - ")[0]),
                      name_entry.get(),
                      description_entry.get()
                  ),
                  refresh_tree()
              ]).grid(row=4, column=1, pady=5)

    tk.Button(window, text="Delete", width=12,
              command=lambda: [
                  delete_course(course_id_entry.get()),
                  refresh_tree()
              ]).grid(row=4, column=2, pady=5)

    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=4, column=3, pady=5)

    refresh_tree()
