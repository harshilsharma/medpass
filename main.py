import os
import tkinter as tk
from ui.app import App
from backend import profile_manager
from backend import ai_summariser
from backend import firebase_sync

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    
    app = App(
        profile_manager=profile_manager,
        ai_summariser=ai_summariser,
        firebase_sync=firebase_sync
    )
    app.mainloop()
