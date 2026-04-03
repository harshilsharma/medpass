import tkinter as tk
from tkinter import ttk
from ui.amd_badge import AMDBadge
from ui.patient_view import PatientView
from ui.doctor_view import DoctorView

class App(tk.Tk):
    def __init__(self, profile_manager, ai_summariser, firebase_sync):
        super().__init__()
        self.title("MedPass")
        self.geometry("800x600")
        self.configure(bg="#1e1e1e")

        self.profile_manager = profile_manager
        self.ai_summariser = ai_summariser
        self.firebase_sync = firebase_sync

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self.badge = AMDBadge(self, cloud_enabled=False)
        self.badge.grid(row=0, column=0, sticky="ew")

        self.nav_frame = tk.Frame(self, bg="#1e1e1e")
        self.nav_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(15, 5))
        
        self.btn_patient = ttk.Button(self.nav_frame, text="My Profile", command=self.show_patient_view)
        self.btn_patient.grid(row=0, column=0, padx=(0, 10), pady=5)

        self.btn_doctor = ttk.Button(self.nav_frame, text="Show Doctor", command=self.show_doctor_view)
        self.btn_doctor.grid(row=0, column=1, padx=(0, 10), pady=5)
        
        self.sep = ttk.Separator(self, orient="horizontal")
        self.sep.grid(row=2, column=0, sticky="ew", padx=15, pady=5)

        self.container = tk.Frame(self, bg="#1e1e1e")
        self.container.grid(row=3, column=0, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        self.current_view = None
        self.show_patient_view()

    def show_patient_view(self):
        if self.current_view:
            self.current_view.destroy()
        self.current_view = PatientView(self.container, self.profile_manager, self.firebase_sync)
        self.current_view.grid(row=0, column=0, sticky="nsew")

    def show_doctor_view(self):
        if self.current_view:
            self.current_view.destroy()
        self.current_view = DoctorView(
            self.container,
            self.profile_manager,
            self.ai_summariser,
            on_back=self.show_patient_view
        )
        self.current_view.grid(row=0, column=0, sticky="nsew")
