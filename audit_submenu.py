import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

def audit_submenu_window():
    window = tk.Toplevel()
    window.title("Audit Logs")
    window.geometry("900x500")

    tree = ttk.Treeview(window)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def load_audit_logs():
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT log_id, tablename, operationtype, operationtime, description
                        FROM audit_log
                        ORDER BY operationtime DESC
                    """)
                    rows = cur.fetchall()

            tree.delete(*tree.get_children())
            tree["columns"] = ["ID","Table","Operation","Time","Data"]
            tree["show"] = "headings"
            for col in tree["columns"]:
                tree.heading(col, text=col)
                tree.column(col, width=150)

            for r in rows:
                tree.insert("", tk.END, values=r)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(window, text="Refresh Logs", command=load_audit_logs).pack(pady=5)
    load_audit_logs()
    main_window()
