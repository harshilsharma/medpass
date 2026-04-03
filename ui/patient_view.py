import tkinter as tk
from tkinter import ttk
from ui.widgets import LabeledField

class PatientView(tk.Frame):
    def __init__(self, parent, profile_manager, firebase_sync):
        super().__init__(parent, bg="#1e1e1e")
        self.profile_manager = profile_manager
        self.firebase_sync = firebase_sync

        self.fields = {}
        self._init_ui()
        self._load_data()

    def _init_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        title_lbl = tk.Label(self, text="My Profile", bg="#1e1e1e", fg="#ffffff", font=("Arial", 12, "bold"))
        title_lbl.grid(row=0, column=0, sticky="w", padx=15, pady=(15, 10))

        self.form_frame = tk.Frame(self, bg="#2b2b2b", highlightbackground="#3a3a3a", highlightthickness=1)
        self.form_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=5)
        self.form_frame.grid_columnconfigure(0, weight=1)

        field_names = [
            "name", "age", "blood type", "allergies",
            "conditions", "medications", "last visit", "notes"
        ]

        for i, name in enumerate(field_names):
            field = LabeledField(self.form_frame, label_text=name.capitalize())
            field.grid(row=i, column=0, sticky="ew", padx=10, pady=5)
            self.fields[name] = field

        self.sync_var = tk.BooleanVar()
        self.sync_cb = tk.Checkbutton(
            self, text="Sync to cloud (optional)", bg="#1e1e1e", fg="#bbbbbb",
            selectcolor="#2b2b2b", activebackground="#1e1e1e", activeforeground="#ffffff",
            variable=self.sync_var
        )
        self.sync_cb.grid(row=2, column=0, sticky="w", padx=15, pady=(15, 5))

        self.save_btn = ttk.Button(self, text="Validate + Save", command=self._save_data)
        self.save_btn.grid(row=3, column=0, sticky="w", padx=15, pady=(5, 15))

        self.msg_label = tk.Label(self, text="", bg="#1e1e1e", fg="#4CAF50", font=("Arial", 10))
        self.msg_label.grid(row=4, column=0, sticky="w", padx=15, pady=5)

    def _load_data(self):
        profile = self.profile_manager.load_profile()
        if not profile:
            return

        data_dict = profile if isinstance(profile, dict) else getattr(profile, "__dict__", {})
        for name, field in self.fields.items():
            key = name.replace(" ", "_")
            val = data_dict.get(key, "")
            if isinstance(val, list):
                val = ", ".join(val)
            field.set_value(val)

    def _save_data(self):
        new_data = {}
        for name, field in self.fields.items():
            key = name.replace(" ", "_")
            val = field.get_value()
            if key in ["allergies", "conditions", "medications"]:
                new_data[key] = [item.strip() for item in val.split(",") if item.strip()]
            else:
                new_data[key] = val

        self.profile_manager.save_profile(new_data)

        if self.sync_var.get() and self.firebase_sync:
            self.firebase_sync.push_profile(new_data)

        self.msg_label.config(text="Saved successfully!")
        self.after(3000, self._clear_msg)

    def _clear_msg(self):
        if self.winfo_exists():
            self.msg_label.config(text="")
