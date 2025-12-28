import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection  

# ===============================
# Database functions
# ===============================

def add_room(building, roomno, capacity):
    """Add a new room to the database."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO Room (building, roomno, capacity)
                    VALUES (%s, %s, %s)
                """, (building, roomno, capacity))
            conn.commit()
        messagebox.showinfo("Success", "Room added successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def update_room(building, roomno, capacity):
    """Update an existing room's capacity."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE Room
                    SET capacity=%s
                    WHERE building=%s AND roomno=%s
                """, (capacity, building, roomno))
            conn.commit()
        messagebox.showinfo("Success", "Room updated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def delete_room(building, roomno):
    """Delete a room from the database."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM Room WHERE building=%s AND roomno=%s", (building, roomno))
            conn.commit()
        messagebox.showinfo("Success", "Room deleted successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")

def get_all_rooms():
    """Retrieve all rooms from the database."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT building, roomno, capacity FROM Room ORDER BY building, roomno")
                return cur.fetchall()
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
        return []

# ===============================
# Tkinter GUI
# ===============================

def room_crud_window():
    """Open a window to manage Room CRUD operations."""
    window = tk.Toplevel()
    window.title("Room Management")
    window.geometry("600x400")

    # --- Input fields ---
    tk.Label(window, text="Building").grid(row=0, column=0, padx=5, pady=5)
    building_entry = tk.Entry(window)
    building_entry.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(window, text="Room Number").grid(row=1, column=0, padx=5, pady=5)
    room_no_entry = tk.Entry(window)
    room_no_entry.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(window, text="Capacity").grid(row=2, column=0, padx=5, pady=5)
    capacity_entry = tk.Entry(window)
    capacity_entry.grid(row=2, column=1, padx=5, pady=5)

    # --- Treeview to display rooms ---
    tree = ttk.Treeview(window, columns=("Building", "RoomNo", "Capacity"), show="headings")
    for col in ("Building", "RoomNo", "Capacity"):
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.grid(row=4, column=0, columnspan=4, padx=10, pady=10)

    # Function to refresh treeview
    def refresh_tree():
        for row in tree.get_children():
            tree.delete(row)
        for room in get_all_rooms():
            tree.insert("", tk.END, values=room)

    # Populate entry fields when selecting a row
    def on_tree_select(event):
        selected = tree.focus()
        if selected:
            values = tree.item(selected, 'values')
            building_entry.delete(0, tk.END)
            building_entry.insert(0, values[0])
            room_no_entry.delete(0, tk.END)
            room_no_entry.insert(0, values[1])
            capacity_entry.delete(0, tk.END)
            capacity_entry.insert(0, values[2])

    tree.bind("<<TreeviewSelect>>", on_tree_select)

    # --- Buttons ---
    tk.Button(window, text="Add", width=12,
              command=lambda: [add_room(building_entry.get(), room_no_entry.get(), capacity_entry.get()), refresh_tree()]).grid(row=3, column=0, pady=5)
    tk.Button(window, text="Update", width=12,
              command=lambda: [update_room(building_entry.get(), room_no_entry.get(), capacity_entry.get()), refresh_tree()]).grid(row=3, column=1, pady=5)
    tk.Button(window, text="Delete", width=12,
              command=lambda: [delete_room(building_entry.get(), room_no_entry.get()), refresh_tree()]).grid(row=3, column=2, pady=5)
    tk.Button(window, text="Refresh", width=12, command=refresh_tree).grid(row=3, column=3, pady=5)

    refresh_tree()  # Load data when window opens
