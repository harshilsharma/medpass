import tkinter as tk
from tkinter import ttk

class LabeledField(tk.Frame):
    def __init__(self, parent, label_text, **kwargs):
        super().__init__(parent, bg="#2b2b2b", **kwargs)
        self.label = tk.Label(self, text=label_text, bg="#2b2b2b", fg="#bbbbbb", font=("Arial", 10))
        self.label.grid(row=0, column=0, padx=10, pady=(6, 2), sticky="w")
        self.entry = ttk.Entry(self)
        self.entry.grid(row=1, column=0, padx=10, pady=(0, 6), sticky="ew")
        self.grid_columnconfigure(0, weight=1)

    def get_value(self):
        return self.entry.get()

    def set_value(self, value):
        self.entry.delete(0, tk.END)
        if value is not None:
            self.entry.insert(0, str(value))

class Spinner(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#2b2b2b", **kwargs)
        self.label = tk.Label(self, text="Loading", bg="#2b2b2b", fg="#ffffff", font=("Arial", 12))
        self.label.grid(row=0, column=0, padx=10, pady=10)
        self.running = False
        self.dots = 0

    def start(self, interval=300):
        self.running = True
        self._animate(interval)

    def stop(self):
        self.running = False

    def _animate(self, interval):
        if not self.running:
            return
        self.dots = (self.dots + 1) % 4
        self.label.config(text="Loading" + "." * self.dots)
        self.after(interval, self._animate, interval)
