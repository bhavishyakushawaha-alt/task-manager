import tkinter as tk
from tkinter import messagebox
import sqlite3
import csv

# --- Database Setup ---
conn = sqlite3.connect("tasks.db")
c = conn.cursor()
c.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                deadline TEXT,
                status TEXT DEFAULT 'Pending',
                category TEXT)""")
conn.commit()

# --- Functions ---
def refresh_tasks():
    task_list.delete(0, tk.END)
    c.execute("SELECT id, title, deadline, status, category FROM tasks")
    for row in c.fetchall():
        task_list.insert(tk.END, f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}")

def add_task():
    title = entry_title.get()
    desc = entry_desc.get()
    deadline = entry_deadline.get()
    category = category_var.get()
    if title.strip() == "":
        messagebox.showwarning("Warning", "Title cannot be empty!")
        return
    c.execute("INSERT INTO tasks (title, description, deadline, category) VALUES (?, ?, ?, ?)",
              (title, desc, deadline, category))
    conn.commit()
    refresh_tasks()

def delete_task():
    try:
        selected = task_list.get(task_list.curselection())
        task_id = selected.split(" | ")[0]
        c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
        refresh_tasks()
    except:
        messagebox.showwarning("Warning", "Select a task to delete!")

def mark_complete():
    try:
        selected = task_list.get(task_list.curselection())
        task_id = selected.split(" | ")[0]
        c.execute("UPDATE tasks SET status='Completed' WHERE id=?", (task_id,))
        conn.commit()
        refresh_tasks()
    except:
        messagebox.showwarning("Warning", "Select a task to mark complete!")

def sort_by_deadline():
    task_list.delete(0, tk.END)
    c.execute("SELECT id, title, deadline, status, category FROM tasks ORDER BY deadline")
    for row in c.fetchall():
        task_list.insert(tk.END, f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}")

def sort_by_status():
    task_list.delete(0, tk.END)
    c.execute("SELECT id, title, deadline, status, category FROM tasks ORDER BY status")
    for row in c.fetchall():
        task_list.insert(tk.END, f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}")

def export_csv():
    c.execute("SELECT * FROM tasks")
    rows = c.fetchall()
    with open("tasks_export.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Title", "Description", "Deadline", "Status", "Category"])
        writer.writerows(rows)
    messagebox.showinfo("Export", "Tasks exported to tasks_export.csv")

# --- UI Setup ---
root = tk.Tk()
root.title("Task Manager App")
root.configure(bg="#f0f0f0")

tk.Label(root, text="Title:", bg="#f0f0f0", fg="blue").grid(row=0, column=0)
entry_title = tk.Entry(root, width=30)
entry_title.grid(row=0, column=1)

tk.Label(root, text="Description:", bg="#f0f0f0", fg="blue").grid(row=1, column=0)
entry_desc = tk.Entry(root, width=30)
entry_desc.grid(row=1, column=1)

tk.Label(root, text="Deadline (YYYY-MM-DD):", bg="#f0f0f0", fg="blue").grid(row=2, column=0)
entry_deadline = tk.Entry(root, width=30)
entry_deadline.grid(row=2, column=1)

tk.Label(root, text="Category:", bg="#f0f0f0", fg="blue").grid(row=0, column=2)
categories = ["Work", "Personal", "Study"]
category_var = tk.StringVar(value=categories[0])
tk.OptionMenu(root, category_var, *categories).grid(row=0, column=3)

tk.Button(root, text="Add Task", command=add_task, bg="#4CAF50", fg="white").grid(row=3, column=0, pady=5)
tk.Button(root, text="Delete Task", command=delete_task, bg="#f44336", fg="white").grid(row=3, column=1, pady=5)
tk.Button(root, text="Mark Complete", command=mark_complete, bg="#2196F3", fg="white").grid(row=3, column=2, pady=5)

task_list = tk.Listbox(root, width=100, height=15, bg="#ffffff", fg="black")
task_list.grid(row=4, column=0, columnspan=4, pady=10)

tk.Button(root, text="Sort by Deadline", command=sort_by_deadline).grid(row=5, column=0)
tk.Button(root, text="Sort by Status", command=sort_by_status).grid(row=5, column=1)
tk.Button(root, text="Export to CSV", command=export_csv).grid(row=5, column=2)

refresh_tasks()
root.mainloop()
