"""Entry point: python main.py"""
import tkinter as tk

from database import init_db
from gui.admin_dashboard import AdminDashboard
from gui.login_window import LoginFrame
from gui.student_dashboard import StudentDashboard


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Portal")
        self.geometry("420x330")
        self.show_login()

    def _switch(self, frame, size):
        for child in self.winfo_children():
            child.destroy()
        self.geometry(size)
        frame.pack(fill="both", expand=True)

    def show_login(self):
        self._switch(LoginFrame(self, self.on_login), "420x330")

    def on_login(self, user):
        if user["role"] == "admin":
            self._switch(AdminDashboard(self, user, self.show_login), "900x560")
        else:
            self._switch(StudentDashboard(self, user, self.show_login), "900x560")


if __name__ == "__main__":
    init_db()
    App().mainloop()
