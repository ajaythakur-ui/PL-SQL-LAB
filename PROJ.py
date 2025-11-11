import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector

# ==============================
# 🧩 DATABASE CONNECTION FUNCTION
# ==============================
def connect_database():
    """Establishes and returns a connection to the MySQL database."""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="2003",  # <<< CHANGE THIS TO YOUR ACTUAL MySQL PASSWORD
            database="student_management"
        )
        return conn
    except mysql.connector.Error as err:
        messagebox.showerror("Database Connection Error", f"Error: {err}")
        return None

# ==============================
# ➕ ADD STUDENT FUNCTION
# ==============================
def add_student():
    """Collects input data and inserts a new student record into all three tables."""
    name = name_entry.get()
    course = course_entry.get()
    attendance = attendance_entry.get()
    marks = marks_entry.get()
    grade = grade_entry.get()

    if not name or not course or not attendance or not marks or not grade:
        messagebox.showerror("Input Error", "All fields are required!")
        return

    conn = connect_database()
    if conn:
        cursor = conn.cursor()
        try:
            # 1. Insert into students
            cursor.execute("INSERT INTO students (name, course) VALUES (%s, %s)", (name, course))
            student_id = cursor.lastrowid # Get the ID of the new student

            # 2. Insert into attendance
            cursor.execute(
                "INSERT INTO attendance (student_id, attendance_percent) VALUES (%s, %s)",
                (student_id, attendance)
            )

            # 3. Insert into results
            cursor.execute(
                "INSERT INTO results (student_id, total_marks, grade) VALUES (%s, %s, %s)",
                (student_id, marks, grade)
            )

            conn.commit()
            messagebox.showinfo("Success", f"Student '{name}' added successfully!")

            # Clear the form fields and refresh data
            name_entry.delete(0, tk.END)
            course_entry.delete(0, tk.END)
            attendance_entry.delete(0, tk.END)
            marks_entry.delete(0, tk.END)
            grade_entry.delete(0, tk.END)
            
            show_data()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Database Error", str(e))
        finally:
            conn.close()
    else:
        messagebox.showerror("Connection Error", "Unable to connect to database.")

# ==============================
# ➖ DELETE STUDENT FUNCTION (NEW)
# ==============================
def delete_student():
    """Deletes the selected student record from the database."""
    selected_item = tree.focus()
    if not selected_item:
        messagebox.showerror("Selection Error", "Please select a student record to delete.")
        return

    # Get the value of the first column (student_id) from the selected row
    values = tree.item(selected_item, 'values')
    student_id_to_delete = values[0]
    student_name = values[1]
    
    confirm = messagebox.askyesno(
        "Confirm Deletion",
        f"Are you sure you want to delete the record for '{student_name}' (ID: {student_id_to_delete})?"
    )

    if confirm:
        conn = connect_database()
        if conn:
            cursor = conn.cursor()
            try:
                # Due to FOREIGN KEY ... ON DELETE CASCADE, deleting from the 'students'
                # table will automatically delete related entries in 'attendance' and 'results'.
                delete_query = "DELETE FROM students WHERE student_id = %s"
                cursor.execute(delete_query, (student_id_to_delete,))
                conn.commit()
                messagebox.showinfo("Success", "Student record deleted successfully!")
                show_data() # Refresh the table
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Database Error", str(e))
            finally:
                conn.close()


# ==============================
# 📋 FETCH AND DISPLAY DATA
# ==============================
def show_data():
    """Fetches all student data from the database and populates the Treeview widget."""
    # Clear the existing data in the treeview
    for row in tree.get_children():
        tree.delete(row)

    conn = connect_database()
    if conn:
        cursor = conn.cursor()
        query = """
        SELECT s.student_id, s.name, s.course, a.attendance_percent, r.total_marks, r.grade
        FROM students s
        JOIN attendance a ON s.student_id = a.student_id
        JOIN results r ON s.student_id = r.student_id
        """
        cursor.execute(query)
        
        # Populate the treeview with fetched data
        for row_data in cursor.fetchall():
            tree.insert("", tk.END, values=row_data)
        
        conn.close()


# ==============================
# 🪟 GUI SETUP
# ==============================
root = tk.Tk()
root.title("Student Management System")
root.geometry("850x650")
root.config(bg="#e3f2fd")

# Title Label
tk.Label(root, text="🎓 Student Management System", font=("Arial", 18, "bold"), bg="#42a5f5", fg="white", pady=10).pack(fill=tk.X)

# --- Input Frame ---
form_frame = tk.Frame(root, bg="#e3f2fd", pady=10)
form_frame.pack(fill=tk.X)

# Form Labels & Entries (Unchanged)
tk.Label(form_frame, text="Name:", font=("Arial", 12), bg="#e3f2fd").grid(row=0, column=0, padx=10, pady=5)
name_entry = tk.Entry(form_frame, width=30)
name_entry.grid(row=0, column=1)

tk.Label(form_frame, text="Course:", font=("Arial", 12), bg="#e3f2fd").grid(row=1, column=0, padx=10, pady=5)
course_entry = tk.Entry(form_frame, width=30)
course_entry.grid(row=1, column=1)

tk.Label(form_frame, text="Attendance (%):", font=("Arial", 12), bg="#e3f2fd").grid(row=2, column=0, padx=10, pady=5)
attendance_entry = tk.Entry(form_frame, width=30)
attendance_entry.grid(row=2, column=1)

tk.Label(form_frame, text="Total Marks:", font=("Arial", 12), bg="#e3f2fd").grid(row=3, column=0, padx=10, pady=5)
marks_entry = tk.Entry(form_frame, width=30)
marks_entry.grid(row=3, column=1)

tk.Label(form_frame, text="Grade:", font=("Arial", 12), bg="#e3f2fd").grid(row=4, column=0, padx=10, pady=5)
grade_entry = tk.Entry(form_frame, width=30)
grade_entry.grid(row=4, column=1)

# --- Button Frame ---
button_frame = tk.Frame(root, bg="#e3f2fd")
button_frame.pack(pady=10)
tk.Button(button_frame, text="Add Student", command=add_student, bg="#42a5f5", fg="white", width=15).grid(row=0, column=0, padx=10)
tk.Button(button_frame, text="Show Data", command=show_data, bg="#66bb6a", fg="white", width=15).grid(row=0, column=1, padx=10)
tk.Button(button_frame, text="Delete Student", command=delete_student, bg="#e57373", fg="white", width=15).grid(row=0, column=2, padx=10) # <<< NEW BUTTON

# --- Table Frame ---
tree_frame = tk.Frame(root)
tree_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

# Table Setup (Treeview)
columns = ("ID", "Name", "Course", "Attendance", "Marks", "Grade")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor=tk.CENTER, width=100 if col != "Name" else 150)
tree.pack(fill=tk.BOTH, expand=True)

# --- Initial Data Load ---
show_data()

# Run GUI
root.mainloop()