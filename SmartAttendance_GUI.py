import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os
import threading
import pandas as pd
from datetime import datetime

# Base dir is the folder this GUI lives in
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def run_register():
    name = entry_name.get().strip()
    user_id = entry_id.get().strip()

    if len(user_id) != 10 or not user_id.isdigit():
        status_label.config(text="❌ ID must be exactly 10 digits.", fg="red")
        return
    if not name:
        status_label.config(text="❌ Name cannot be empty.", fg="red")
        return

    status_label.config(text="⏳ Registering user... Please wait.", fg="blue")

    def register_task():
        try:
            script_path = os.path.join(BASE_DIR, "register_face.py")
            subprocess.run([sys.executable, script_path], check=True)
        except Exception as e:
            status_label.config(text=f"❌ Registration failed: {e}", fg="red")
        else:
            status_label.config(text=f"✅ Registration complete for {name}.", fg="green")

    threading.Thread(target=register_task).start()

def run_login():
    status_label.config(text="⏳ Starting login camera...", fg="blue")

    def login_task():
        try:
            script_path = os.path.join(BASE_DIR, "login.py")
            subprocess.run([sys.executable, script_path], check=True)
        except Exception as e:
            status_label.config(text=f"❌ Login failed: {e}", fg="red")
        else:
            status_label.config(text="✅ Login camera closed.", fg="green")

    threading.Thread(target=login_task).start()

def open_logout_window():
    logout_win = tk.Toplevel(root)
    logout_win.title("Manual Logout")
    logout_win.geometry("300x200")

    tk.Label(logout_win, text="Enter Name or ID:").pack(pady=5)
    entry_logout = tk.Entry(logout_win, width=25)
    entry_logout.pack(pady=5)

    added_list = []

    def add_entry():
        entry = entry_logout.get().strip()
        if entry:
            added_list.append(entry)
            entry_logout.delete(0, tk.END)
            status_label.config(text=f"Added: {entry}", fg="blue")

    def finish_logout():
        manual_file = os.path.join(BASE_DIR, "manual_logout.txt")
        with open(manual_file, "w") as f:
            for item in added_list:
                f.write(f"{item}\n")
        logout_win.destroy()
        status_label.config(text="✅ Manual entries saved. Running logout...", fg="green")
        run_logout_subprocess()

    tk.Button(logout_win, text="Add", command=add_entry).pack(pady=5)
    tk.Button(logout_win, text="Done", command=finish_logout).pack(pady=5)

def run_logout_subprocess():
    def logout_task():
        script_path = os.path.join(BASE_DIR, "logout.py")
        subprocess.run([sys.executable, script_path], check=True)
    threading.Thread(target=logout_task).start()

def view_users():
    user_file = os.path.join(BASE_DIR, "user_ids.csv")
    if not os.path.exists(user_file):
        messagebox.showinfo("Registered Users", "No user IDs file found.")
        return

    df = pd.read_csv(user_file)
    show_dataframe_popup(df, "Registered Users")

def view_attendance():
    now = datetime.now()
    month_file = os.path.join(BASE_DIR, "attendance", f"attendance_{now.year}_{now.month:02}.csv")

    if not os.path.exists(month_file):
        messagebox.showinfo("Attendance Log", "No attendance file found for this month.")
        return

    df = pd.read_csv(month_file)
    show_dataframe_popup(df, f"Attendance Log ({now.year}-{now.month:02})")

def show_dataframe_popup(df, title):
    popup = tk.Toplevel(root)
    popup.title(title)
    popup.geometry("600x400")

    text_widget = tk.Text(popup, wrap="none")
    text_widget.pack(expand=True, fill="both")

    scroll_y = tk.Scrollbar(popup, orient="vertical", command=text_widget.yview)
    scroll_y.pack(side="right", fill="y")
    text_widget.configure(yscrollcommand=scroll_y.set)

    scroll_x = tk.Scrollbar(popup, orient="horizontal", command=text_widget.xview)
    scroll_x.pack(side="bottom", fill="x")
    text_widget.configure(xscrollcommand=scroll_x.set)

    text_widget.insert("1.0", df.to_string(index=False))

# --- GUI Layout ---
root = tk.Tk()
root.title("SmartAttendance")

root.geometry("400x500")
root.resizable(False, False)

label_title = tk.Label(root, text="SmartAttendance System", font=("Helvetica", 16, "bold"))
label_title.pack(pady=10)

label_name = tk.Label(root, text="Full Name:")
label_name.pack(pady=2)
entry_name = tk.Entry(root, width=30)
entry_name.pack(pady=2)

label_id = tk.Label(root, text="10-Digit ID:")
label_id.pack(pady=2)
entry_id = tk.Entry(root, width=30)
entry_id.pack(pady=2)

btn_register = tk.Button(root, text="Register New Face", width=30, command=run_register)
btn_register.pack(pady=10)

btn_login = tk.Button(root, text="Start Login Camera", width=30, command=run_login)
btn_login.pack(pady=10)

btn_logout = tk.Button(root, text="Manual Logout", width=30, command=open_logout_window)
btn_logout.pack(pady=10)

btn_view_users = tk.Button(root, text="View Registered Users", width=30, command=view_users)
btn_view_users.pack(pady=5)

btn_view_attendance = tk.Button(root, text="View Attendance Log", width=30, command=view_attendance)
btn_view_attendance.pack(pady=5)

status_label = tk.Label(root, text="", fg="blue")
status_label.pack(pady=10)

root.mainloop()
