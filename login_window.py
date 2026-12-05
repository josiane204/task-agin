"""Login screen."""
import tkinter as tk
from tkinter import ttk, messagebox

import auth


class LoginFrame(ttk.Frame):
    def __init__(self, parent, on_success):
        super().__init__(parent, padding=40)
        self.on_success = on_success
        ttk.Label(self, text="Student Portal", font=("Segoe UI", 20, "bold")).pack(pady=(0, 20))
        ttk.Label(self, text="Student ID").pack(anchor="w")
        self.username = ttk.Entry(self, width=30)
        self.username.pack(pady=(0, 10))
        ttk.Label(self, text="Password").pack(anchor="w")
        self.password = ttk.Entry(self, width=30, show="*")
        self.password.pack(pady=(0, 15))
        ttk.Button(self, text="Login", command=self.submit).pack(fill="x")
        self.password.bind("<Return>", lambda _e: self.submit())
        self.username.focus()

    def submit(self):
        username, password = self.username.get(), self.password.get()
        if not username or not password:                       # required-fields validation
            messagebox.showwarning("Missing data", "Please enter both ID and password.")
            return
        user = auth.login(username, password)
        if user is None:
            messagebox.showerror("Login failed", "Incorrect ID or password.")
            self.password.delete(0, tk.END)
            return
        self.on_success(user)
