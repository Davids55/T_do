import json
import os
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox
from calendar import monthcalendar, monthrange

class TodoCalendarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Todo Calendar")
        self.root.geometry("1500x700")
        
        self.data_file = "todos.json"
        self.todos = self.load_data()
        self.current_date = datetime.now()
        self.selected_date = self.current_date.date()
        
        self.setup_ui()
        self.show_warnings()
        
    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r") as f:
                return json.load(f)
        return {}
    
    def save_data(self):
        with open(self.data_file, "w") as f:
            json.dump(self.todos, f, indent=2)
    
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Calendar section
        cal_frame = ttk.LabelFrame(main_frame, text="Calendar", padding=10)
        cal_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.calendar_labels = []
        self.display_calendars(cal_frame)
        
        # Todo section
        todo_frame = ttk.LabelFrame(main_frame, text="Tasks", padding=10)
        todo_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        self.todo_listbox = tk.Listbox(todo_frame, height=15)
        self.todo_listbox.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(todo_frame, orient=tk.VERTICAL, command=self.todo_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.todo_listbox.config(yscrollcommand=scrollbar.set)
        
        # Add task section
        input_frame = ttk.Frame(todo_frame)
        input_frame.pack(fill=tk.X, pady=5)
        
        self.task_entry = ttk.Entry(input_frame)
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        ttk.Button(input_frame, text="Add", command=self.add_task).pack(side=tk.LEFT, padx=2)
        ttk.Button(input_frame, text="Complete", command=self.toggle_complete).pack(side=tk.LEFT, padx=2)
        ttk.Button(input_frame, text="Delete", command=self.delete_task).pack(side=tk.LEFT, padx=2)
        
        # Bottom info
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.counter_label = ttk.Label(bottom_frame, text="", font=("Arial", 10, "bold"))
        self.counter_label.pack(anchor=tk.SE)
        
        self.update_display()
    
    def display_calendars(self, parent):
        months_data = []
        for i in range(6):
            date = self.current_date + timedelta(days=30*i)
            months_data.append(date)
        
        for idx, month_date in enumerate(months_data):
            row = idx // 3   # integer division → new row every 3 items
            col = idx % 3    # cycles 0,1,2
    
            self.draw_calendar(parent, month_date, row, col)
    
    def draw_calendar(self, parent, date, row, col):
        frame = ttk.LabelFrame(parent, text=f"{date.strftime('%B %Y')}", padding=5)
        frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, day in enumerate(days):
            ttk.Label(frame, text=day, font=("Arial", 8, "bold")).grid(row=0, column=i)
        
        cal = monthcalendar(date.year, date.month)
        today = self.current_date.date()
        
        for week_num, week in enumerate(cal):
            for day_num, day in enumerate(week):
                if day == 0:
                    continue
                
                current = date.replace(day=day).date()
                btn_text = str(day)
                bg_color = "lightblue" if current == today else "white"
                
                btn = tk.Button(
                    frame, text=btn_text, width=3, bg=bg_color,
                    command=lambda d=current: self.select_date(d)
                )
                btn.grid(row=week_num+1, column=day_num, padx=2, pady=2)
    
    def select_date(self, date):
        self.selected_date = date
        self.update_display()
    
    def add_task(self):
        task = self.task_entry.get()
        if not task:
            messagebox.showwarning("Input Error", "Enter a task")
            return
        
        date_key = str(self.selected_date)
        if date_key not in self.todos:
            self.todos[date_key] = []
        
        self.todos[date_key].append({"task": task, "completed": False})
        self.task_entry.delete(0, tk.END)
        self.save_data()
        self.update_display()
    
    def toggle_complete(self):
        selection = self.todo_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        date_key = str(self.selected_date)
        if date_key in self.todos and idx < len(self.todos[date_key]):
            self.todos[date_key][idx]["completed"] = not self.todos[date_key][idx]["completed"]
            self.save_data()
            self.update_display()
    
    def delete_task(self):
        selection = self.todo_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        date_key = str(self.selected_date)
        if date_key in self.todos and idx < len(self.todos[date_key]):
            self.todos[date_key].pop(idx)
            self.save_data()
            self.update_display()
    
    def update_display(self):
        self.todo_listbox.delete(0, tk.END)
        date_key = str(self.selected_date)
        
        if date_key in self.todos:
            for item in self.todos[date_key]:
                prefix = "[✓]" if item["completed"] else "[ ]"
                self.todo_listbox.insert(tk.END, f"{prefix} {item['task']}")
        
        self.update_counter()
    
    def update_counter(self):
        total_completed = sum(
            sum(1 for t in tasks if t["completed"])
            for tasks in self.todos.values()
        )
        self.counter_label.config(text=f"Completed: {total_completed}")
    
    def show_warnings(self):
        today = self.current_date.date()
        tomorrow = today + timedelta(days=1)
        
        warnings = []
        for date in [today, tomorrow]:
            date_key = str(date)
            if date_key in self.todos:
                incomplete = [t for t in self.todos[date_key] if not t["completed"]]
                if incomplete:
                    day_name = "Today" if date == today else "Tomorrow"
                    warnings.append(f"{day_name}: {len(incomplete)} incomplete task(s)")
        
        if warnings:
            messagebox.showinfo("Task Warnings", "\n".join(warnings))

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoCalendarApp(root)
    root.mainloop()