"""Student screen: GPA, grades table and score chart."""
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import services


class StudentDashboard(ttk.Frame):
    def __init__(self, parent, user, on_logout):
        super().__init__(parent, padding=15)
        self.student = services.get_student_by_user(user["user_id"])

        # ---- header ----
        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text=f"Welcome, {self.student['full_name']}",
                  font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=on_logout).pack(side="right")
        ttk.Label(self, text=f"{self.student['major']} - Year {self.student['year_level']}"
                  ).pack(anchor="w")

        self.gpa_label = ttk.Label(self, font=("Segoe UI", 14, "bold"))
        self.gpa_label.pack(anchor="w", pady=8)

        # ---- semester filter ----
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        ttk.Label(bar, text="Semester:").pack(side="left")
        self.semester = ttk.Combobox(bar, values=["All"] + services.get_semesters(),
                                     state="readonly", width=15)
        self.semester.set("All")
        self.semester.pack(side="left", padx=5)
        self.semester.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        # ---- table + chart ----
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, pady=10)
        cols = ("code", "name", "credits", "semester", "score", "grade")
        self.tree = ttk.Treeview(body, columns=cols, show="headings", height=12)
        for col, width in zip(cols, (70, 170, 60, 90, 60, 50)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(side="left", fill="y")

        self.figure = Figure(figsize=(5, 3.5), dpi=90)
        self.canvas = FigureCanvasTkAgg(self.figure, master=body)
        self.canvas.get_tk_widget().pack(side="left", fill="both", expand=True, padx=(10, 0))
        self.refresh()

    def refresh(self):
        grades = services.get_student_grades(self.student["student_id"], self.semester.get())
        self.tree.delete(*self.tree.get_children())
        for g in grades:
            self.tree.insert("", "end", values=(g["code"], g["name"], g["credit_hours"],
                                                g["semester"], g["score"],
                                                services.score_to_grade(g["score"])[0]))
        gpa = services.calculate_gpa(grades)
        credits = sum(g["credit_hours"] for g in grades)
        self.gpa_label.config(text=f"GPA: {gpa:.2f} / 4.00     Credit hours: {credits}")

        # bar chart of scores per course
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        labels = [g["code"] for g in grades]
        scores = [g["score"] for g in grades]
        colors = ["#2e7d32" if s >= 60 else "#c62828" for s in scores]
        ax.bar(labels, scores, color=colors)
        ax.axhline(60, color="gray", linestyle="--", linewidth=1)
        ax.set_ylim(0, 100)
        ax.set_title("Scores per course")
        ax.tick_params(axis="x", rotation=60, labelsize=7)
        self.figure.tight_layout()
        self.canvas.draw()
