import tkinter as tk

class AMDBadge(tk.Frame):
    def __init__(self, parent, cloud_enabled=False, **kwargs):
        super().__init__(parent, bg="#1e1e1e", **kwargs)
        self.cloud_enabled = cloud_enabled

        self.left_label = tk.Label(
            self, text="MedPass", fg="#4CAF50", bg="#1e1e1e", font=("Arial", 12, "bold")
        )
        self.left_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.center_label = tk.Label(
            self, text="● AMD Ryzen AI · Local by default", fg="#FF7F50", bg="#1e1e1e", font=("Arial", 10)
        )
        self.center_label.grid(row=0, column=1, padx=10, pady=5)

        cloud_text = "Cloud: ON" if self.cloud_enabled else "Cloud: OFF"
        self.right_label = tk.Label(
            self, text=cloud_text, fg="white", bg="#1e1e1e", font=("Arial", 10)
        )
        self.right_label.grid(row=0, column=2, padx=10, pady=5, sticky="e")
        
        self.grid_columnconfigure(1, weight=1)

    def update_cloud_status(self, enabled):
        self.cloud_enabled = enabled
        cloud_text = "Cloud: ON" if enabled else "Cloud: OFF"
        self.right_label.config(text=cloud_text)
