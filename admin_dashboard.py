"""Admin screen: student search/filter and the Reports & Statistics tab."""
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import services


class AdminDashboard(ttk.Frame):
    def __init__(self, parent, user, on_logout):
        super().__init__(parent, padding=15)
        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="Admin Panel", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=on_logout).pack(side="right")

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, pady=10)
        self.students_tab = ttk.Frame(tabs, padding=10)
        self.reports_tab = ttk.Frame(tabs, padding=10)
        tabs.add(self.students_tab, text="Students")
        tabs.add(self.reports_tab, text="Reports & Statistics")
        self.build_students_tab()
        self.build_reports_tab()

    # ---------------- Students tab ----------------
    def build_students_tab(self):
        bar = ttk.Frame(self.students_tab)
        bar.pack(fill="x")
        ttk.Label(bar, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(bar, textvariable=self.search_var, width=25)
        entry.pack(side="left", padx=5)
        entry.bind("<KeyRelease>", lambda _e: self.load_students())
        ttk.Label(bar, text="Major:").pack(side="left", padx=(15, 0))
        self.major = ttk.Combobox(bar, values=["All"] + services.get_majors(),
                                  state="readonly", width=20)
        self.major.set("All")
        self.major.pack(side="left", padx=5)
        self.major.bind("<<ComboboxSelected>>", lambda _e: self.load_students())
        ttk.Button(bar, text="View grades", command=self.view_grades).pack(side="right")

        cols = ("code", "name", "major", "year", "gpa")
        self.tree = ttk.Treeview(self.students_tab, columns=cols, show="headings", height=14)
        for col, width in zip(cols, (100, 180, 160, 60, 70)):
            self.tree.heading(col, text=col.upper() if col == "gpa" else col.capitalize())
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, pady=10)
        self.load_students()

    def load_students(self):
        self.tree.delete(*self.tree.get_children())
        for s in services.search_students(self.search_var.get(), self.major.get()):
            self.tree.insert("", "end", iid=s["student_id"],
                             values=(s["code"], s["full_name"], s["major"],
                                     s["year_level"], f"{s['gpa']:.2f}"))

    def view_grades(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select a student", "Please select a student first.")
            return
        student_id = int(selected[0])
        name = self.tree.item(selected[0])["values"][1]
        win = tk.Toplevel(self)
        win.title(f"Grades - {name}")
        tree = ttk.Treeview(win, columns=("code", "name", "semester", "score"),
                            show="headings", height=10)
        for col in ("code", "name", "semester", "score"):
            tree.heading(col, text=col.capitalize())
            tree.column(col, width=120, anchor="center")
        tree.pack(padx=10, pady=10)
        for g in services.get_student_grades(student_id):
            tree.insert("", "end", values=(g["code"], g["name"], g["semester"], g["score"]))

    # ---------------- Reports tab ----------------
    def build_reports_tab(self):
        figure = Figure(figsize=(10, 4), dpi=90)
        canvas = FigureCanvasTkAgg(figure, master=self.reports_tab)
        canvas.get_tk_widget().pack(fill="both", expand=True)

        # Report 1: average score per course
        data = services.report_course_averages()
        ax1 = figure.add_subplot(121)
        ax1.barh([d["code"] for d in data], [d["avg_score"] for d in data], color="#1565c0")
        ax1.set_xlim(0, 100)
        ax1.set_title("Report 1: Average score per course")
        ax1.invert_yaxis()
        for i, d in enumerate(data):
            ax1.text(d["avg_score"] + 1, i, f"{d['avg_score']} ({d['pass_rate']}% pass)",
                     va="center", fontsize=7)

        # Report 2: grade distribution
        dist = services.report_grade_distribution()
        ax2 = figure.add_subplot(122)
        ax2.bar(dist.keys(), dist.values(), color="#ef6c00")
        ax2.set_title("Report 2: Grade distribution")
        ax2.set_ylabel("Number of grades")
        figure.tight_layout()
        canvas.draw()
