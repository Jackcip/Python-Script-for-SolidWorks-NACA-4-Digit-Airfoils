# utils.py

import os
import subprocess
from tkinter import messagebox
from config import SOLIDWORKS_PATHS

def find_solidworks_path():
    """Return the first valid SolidWorks path found, or None if not found."""
    for path in SOLIDWORKS_PATHS:
        if os.path.exists(path):
            return path
    return None

def open_solidworks():
    """Launch SolidWorks if installed in a known location."""
    path = find_solidworks_path()
    if path:
        subprocess.Popen([path])
        messagebox.showinfo("SolidWorks", "SolidWorks is starting...")
    else:
        messagebox.showerror("Error", "SolidWorks installation path not found.\nPlease open it manually.")
