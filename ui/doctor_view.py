import tkinter as tk
from tkinter import ttk
import threading
from ui.widgets import Spinner

class DoctorView(tk.Frame):
    def __init__(self, parent, profile_manager, ai_summariser, on_back):
        super().__init__(parent, bg="#1e1e1e")
        self.profile_manager = profile_manager
        self.ai_summariser = ai_summariser
        self.on_back = on_back
        self.state = "idle"

        self._init_ui()
        self._start_loading()

    def _init_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.title_label = tk.Label(self, text="Patient Summary", bg="#1e1e1e", fg="#ffffff", font=("Arial", 12, "bold"))
        self.title_label.grid(row=0, column=0, pady=(15, 10), padx=15, sticky="w")

        self.card_frame = tk.Frame(self, bg="#2b2b2b", highlightbackground="#3a3a3a", highlightthickness=1)
        self.card_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=5)
        self.card_frame.grid_columnconfigure(0, weight=1)
        self.card_frame.grid_rowconfigure(0, weight=1)

        self.text_widget = tk.Text(self.card_frame, wrap="word", state=tk.DISABLED, bg="#2b2b2b", fg="#ffffff", insertbackground="white", bd=0, highlightthickness=0, font=("Arial", 10))
        self.text_widget.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.scrollbar = ttk.Scrollbar(self.card_frame, command=self.text_widget.yview)
        self.scrollbar.grid(row=0, column=1, sticky="ns", pady=10, padx=(0, 10))
        self.text_widget.config(yscrollcommand=self.scrollbar.set)

        self.text_widget.tag_configure("critical", foreground="#ff4c4c", font=("Arial", 10, "bold"))

        self.spinner = Spinner(self.card_frame)

        self.sep = ttk.Separator(self, orient="horizontal")
        self.sep.grid(row=2, column=0, sticky="ew", padx=15, pady=(10, 5))

        self.bottom_frame = tk.Frame(self, bg="#1e1e1e")
        self.bottom_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=(5, 15))
        self.bottom_frame.grid_columnconfigure(1, weight=1)

        self.back_button = ttk.Button(self.bottom_frame, text="Back", command=self.on_back)
        self.back_button.grid(row=0, column=0, sticky="w")

        self.info_label = tk.Label(self.bottom_frame, text="Generated via Google Gemini · Stored locally · AMD AI", bg="#1e1e1e", fg="#bbbbbb", font=("Arial", 9))
        self.info_label.grid(row=0, column=1, sticky="e")

    def _start_loading(self):
        self.state = "loading"
        self._show_spinner()
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.config(state=tk.DISABLED)

        try:
            profile = self.profile_manager.load_profile()
        except Exception as e:
            self._handle_error(f"Error loading profile: {e}")
            return

        thread = threading.Thread(
            target=self._fetch_summary_worker,
            args=(profile,),
            daemon=True
        )
        thread.start()

    def _fetch_summary_worker(self, profile):
        try:
            summary = self.ai_summariser.generate_summary(profile)
            self.after(0, self._on_summary_ready, summary)
        except Exception as e:
            self.after(0, self._handle_error, f"Error generating summary: {e}")

    def _on_summary_ready(self, summary):
        if not self.winfo_exists():
            return
            
        self.state = "loaded"
        self._hide_spinner()

        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete("1.0", tk.END)

        lines = summary.split("\n")
        for i, line in enumerate(lines):
            suffix = "\n" if i < len(lines) - 1 else ""
            if "CRITICAL" in line:
                self.text_widget.insert(tk.END, line + suffix, "critical")
            else:
                self.text_widget.insert(tk.END, line + suffix)

        self.text_widget.config(state=tk.DISABLED)

    def _handle_error(self, error_msg):
        if not self.winfo_exists():
            return
            
        self.state = "loaded"
        self._hide_spinner()
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.insert(tk.END, error_msg, "critical")
        self.text_widget.config(state=tk.DISABLED)

    def _show_spinner(self):
        self.spinner.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.spinner.start()

    def _hide_spinner(self):
        self.spinner.stop()
        self.spinner.place_forget()
