import tkinter as tk

from attendance import add_attendance
from marks import add_mark, eligible_resit, students_failed, disqualifying_marks, avg_marks_course_group, students_excluded
from tkinter import ttk   # Modern widgets like Treeview, Combobox
import tkinter as tk
from tkinter import Toplevel # Create new popup windows
from tkinter import messagebox    # Popup dialogs for messages/errors
 


def show_results(win, results, columns, start_row):
    tree = ttk.Treeview(win) #win : parent window that contains this Treeview.
    tree["columns"] = columns
    tree.heading("#0", text="", anchor=tk.W) #anchor=tk.W: aligns the (empty "") text to the left.
    tree.column("#0", width=0, stretch=tk.NO)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor=tk.CENTER, width=100) #Centers the text in the column
    for row in results:
        tree.insert("", tk.END, values=row) # insert row at the end of the table ("" no parent)

    tree.grid(row=start_row, column=0, columnspan=2, pady=10)  


def process_grades():
    

    win = Toplevel()  #new win on top of the main win
    win.title("Grade Processing Results")

    tk.Label(win, text="Course ID:").grid(row=0, column=0)
    course_entry = tk.Entry(win) #a text input box for user to enter the course ID.
    course_entry.grid(row=0, column=1)

    

    def run_processing():
        try:
            course_id = int(course_entry.get()) #Gets the text typed by the use
           
            avg_results = avg_marks_course_group(course_id)
            failed_results = students_failed(course_id, 50)

            for widget in win.winfo_children(): # returns a list of all widgets inside that window.(for through every widget in that window)
                if isinstance(widget, ttk.Treeview): #checks the type of a variable.(Is this widget a ttk.Treeview?)
                    widget.destroy() #clear previous results before showing new ones.

            # Show average marks starting at row 3 (since 1 is for course and 2 is for department )
            show_results(win, avg_results, ["Student ID", "Group", "Section", "Average Mark"], start_row=3)

            # Show failed students starting at row 5 (to avoid overlapping we avoid 4)
            show_results(win, failed_results, ["Student ID"], start_row=7)


        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(win, text="Run", command=run_processing).grid(row=2, columnspan=2, pady=5)# Create a "Run" button that calls run_processing() when clicked



def main_menu():
    root = tk.Tk()
    root.title("Student Management App")
    root.geometry("400x300")  

    tk.Label(root, text="Main Menu", font=("Arial", 16)).pack(pady=10)

    # Buttons for the different tasks
    tk.Button(root, text="Add/Update Attendance", width=30, command=open_attendance_window).pack(pady=5)
    tk.Button(root, text="Add/Update Marks", width=30, command=open_marks_window).pack(pady=5)
    tk.Button(root, text="Grade Processing", width=30, command=process_grades).pack(pady=5)
    tk.Button(root, text="Query Results f–j", width=30, command=open_queries_window).pack(pady=5)

    root.mainloop() # Start the GUI event loop (keeps the window open and responsive)



def open_attendance_window():
    win = tk.Toplevel()  
    win.title("Attendance Form")

    tk.Label(win, text="Student ID:").grid(row=0, column=0)
    student_id_entry = tk.Entry(win)
    student_id_entry.grid(row=0, column=1)

    tk.Label(win, text="Course ID:").grid(row=1, column=0)
    course_id_entry = tk.Entry(win)
    course_id_entry.grid(row=1, column=1)

    tk.Label(win, text="Department ID:").grid(row=2, column=0)
    department_id_entry = tk.Entry(win)
    department_id_entry.grid(row=2, column=1)

    tk.Label(win, text="Activity Name:").grid(row=3, column=0)
    activity_entry = tk.Entry(win)
    activity_entry.grid(row=3, column=1)

    tk.Label(win, text="Date (YYYY-MM-DD):").grid(row=4, column=0)
    date_entry = tk.Entry(win)
    date_entry.grid(row=4, column=1)

    tk.Label(win, text="Present (True/False):").grid(row=5, column=0)
    present_entry = tk.Entry(win)
    present_entry.grid(row=5, column=1)

    def submit_attendance():
        try:
            add_attendance(
                int(student_id_entry.get()),
                int(course_id_entry.get()),
                int(department_id_entry.get()),
                activity_entry.get(),
                date_entry.get(),
                present_entry.get().lower() == "true"
            )
            messagebox.showinfo("Success", "Attendance added/updated!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(win, text="Submit", command=submit_attendance).grid(row=6, columnspan=2, pady=10)

 
def open_marks_window():
    win = tk.Toplevel()
    win.title("Marks Form")

    tk.Label(win, text="Student ID:").grid(row=0, column=0)
    student_id_entry = tk.Entry(win)
    student_id_entry.grid(row=0, column=1)

    tk.Label(win, text="Course ID:").grid(row=1, column=0)
    course_id_entry = tk.Entry(win)
    course_id_entry.grid(row=1, column=1)

    tk.Label(win, text="Department ID:").grid(row=2, column=0)
    department_id_entry = tk.Entry(win)
    department_id_entry.grid(row=2, column=1)

    tk.Label(win, text="Activity Name:").grid(row=3, column=0)
    activity_entry = tk.Entry(win)
    activity_entry.grid(row=3, column=1)

    tk.Label(win, text="Evaluation Type:").grid(row=4, column=0)
    eval_entry = tk.Entry(win)
    eval_entry.grid(row=4, column=1)

    tk.Label(win, text="Mark:").grid(row=5, column=0)
    mark_entry = tk.Entry(win)
    mark_entry.grid(row=5, column=1)

    def submit_mark():
        try:
            add_mark(
                int(student_id_entry.get()),
                int(course_id_entry.get()),
                int(department_id_entry.get()),
                activity_entry.get(),
                eval_entry.get(),
                float(mark_entry.get())
            )
            messagebox.showinfo("Success", "Mark added/updated!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(win, text="Submit", command=submit_mark).grid(row=6, columnspan=2, pady=10)


def open_queries_window():
    win = tk.Toplevel()
    win.title("Query Results")

    #Input Fields 
    tk.Label(win, text="Course ID:").grid(row=0, column=0, pady=2)
    course_entry = tk.Entry(win)
    course_entry.grid(row=0, column=1, pady=2)

    tk.Label(win, text="Group ID:").grid(row=1, column=0, pady=2)
    group_entry = tk.Entry(win)
    group_entry.grid(row=1, column=1, pady=2)

    tk.Label(win, text="Threshold (for marks):").grid(row=2, column=0, pady=2)
    threshold_entry = tk.Entry(win)
    threshold_entry.grid(row=2, column=1, pady=2)

    tk.Label(win, text="Min Attendance (for exclusions):").grid(row=3, column=0, pady=2)
    min_att_entry = tk.Entry(win)
    min_att_entry.grid(row=3, column=1, pady=2)

    result_box = tk.Text(win, width=70, height=15)
    result_box.grid(row=6, columnspan=2, pady=10)

    # Query Functions 
    def run_disqualifying_marks():
        try:
            course_id = int(course_entry.get())
            threshold = float(threshold_entry.get())
            results = disqualifying_marks(course_id, threshold)
            result_box.delete(1.0, tk.END) # Clear the result_box from start to end
            result_box.insert(tk.END, "Student ID | Average Mark\n")
            result_box.insert(tk.END, "-"*30 + "\n")
            for r in results:
                result_box.insert(tk.END, f"{r[0]} | {r[1]}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_avg_marks_course_group():
        try:
            course_id = int(course_entry.get())
            group_id = group_entry.get().strip() #.strip():removes extra spaces from the start and end of the string 
            results = avg_marks_course_group(course_id, group_id)
            result_box.delete(1.0, tk.END)
            result_box.insert(tk.END, "Student ID | Group | Section | Average Mark\n")
            result_box.insert(tk.END, "-"*50 + "\n")
            for r in results:
                result_box.insert(tk.END, f"{r[0]} | {r[1]} | {r[2]} | {r[3]}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_students_failed():
        try:
            course_id = int(course_entry.get())
            threshold = float(threshold_entry.get())
            results = students_failed(course_id, threshold)
            result_box.delete(1.0, tk.END)
            result_box.insert(tk.END, "Student ID\n")
            result_box.insert(tk.END, "-"*15 + "\n")
            for r in results:
                result_box.insert(tk.END, f"{r[0]}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_eligible_resit():
        try:
            course_id = int(course_entry.get())
            threshold = float(threshold_entry.get())
            results = eligible_resit(course_id, threshold)
            result_box.delete(1.0, tk.END)
            result_box.insert(tk.END, "Student ID\n")
            result_box.insert(tk.END, "-"*15 + "\n")
            for r in results:
                result_box.insert(tk.END, f"{r[0]}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_students_excluded():
        try:
            course_id = int(course_entry.get())
            mark_threshold = float(threshold_entry.get())
            min_attendance = int(min_att_entry.get())
            results = students_excluded(course_id, mark_threshold, min_attendance)
            result_box.delete(1.0, tk.END)
            result_box.insert(tk.END, "Student ID\n")
            result_box.insert(tk.END, "-"*15 + "\n")
            for r in results:
                result_box.insert(tk.END, f"{r[0]}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # Buttons
    tk.Button(win, text="f) Disqualifying Marks", width=30, command=run_disqualifying_marks).grid(row=4, column=0, pady=5)
    tk.Button(win, text="g) Avg Marks by Course & Group", width=30, command=run_avg_marks_course_group).grid(row=4, column=1, pady=5)
    tk.Button(win, text="h) Students Failed Module", width=30, command=run_students_failed).grid(row=5, column=0, pady=5)
    tk.Button(win, text="i) Eligible for Resit", width=30, command=run_eligible_resit).grid(row=5, column=1, pady=5)
    tk.Button(win, text="j) Students Excluded", width=30, command=run_students_excluded).grid(row=7, column=0, columnspan=2, pady=5)
