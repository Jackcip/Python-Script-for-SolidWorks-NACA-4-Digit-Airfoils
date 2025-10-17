# gui.py

import os
import tkinter as tk
from tkinter import filedialog, messagebox
from ttkbootstrap import Style
from ttkbootstrap import ttk
from config import DEFAULT_SAVE_PATH, GUI_THEME
from utils import open_solidworks
from naca_generator import generate_and_import

save_path = DEFAULT_SAVE_PATH

def choose_save_folder():
    """Select folder to save the generated CSV file."""
    global save_path
    folder = filedialog.askdirectory()
    if folder:
        save_path = folder
        label_save_path.config(text=f"Save path: {save_path}")

def on_generate():
    """Generate and import NACA profile when the user clicks the button."""
    code = entry_code.get().strip()
    if len(code) != 4 or not code.isdigit():
        messagebox.showerror("Error", "Invalid NACA code. Use a 4-digit code (e.g., 2412).")
        return
    try:
        n_points = int(entry_points.get().strip())
        scale = float(entry_scale.get().strip())
    except:
        messagebox.showerror("Error", "Invalid values for points or scale.")
        return

    filename = f"NACA{code}.csv"
    filepath = os.path.join(save_path, filename)

    try:
        progress_bar.start(10)
        generate_and_import(code, n_points, scale, filepath, update_progress)
        progress_bar.stop()
        progress_bar['value'] = 100
        messagebox.showinfo("Success", f"Profile generated and imported.\nFile saved at:\n{filepath}")
    except Exception as e:
        progress_bar.stop()
        progress_bar['value'] = 0
        messagebox.showerror("Error", f"Operation failed:\n{e}")

def update_progress(value):
    """Update the progress bar during point insertion."""
    progress_bar['value'] = value
    root.update_idletasks()

# GUI setup
style = Style(theme=GUI_THEME)
root = style.master
root.title("NACA Profile Generator")
root.geometry("470x400")
root.resizable(False, False)

ttk.Label(root, text="NACA Profile Generator", font=("Segoe UI", 16, "bold")).pack(pady=10)

frame = ttk.Frame(root, padding=10)
frame.pack(fill=tk.X)

ttk.Label(frame, text="NACA Code (4 digits):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
entry_code = ttk.Entry(frame)
entry_code.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(frame, text="Points:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
entry_points = ttk.Entry(frame)
entry_points.insert(0, "100")
entry_points.grid(row=1, column=1, padx=5, pady=5)

ttk.Label(frame, text="Scale:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
entry_scale = ttk.Entry(frame)
entry_scale.insert(0, "1.0")
entry_scale.grid(row=2, column=1, padx=5, pady=5)

ttk.Button(root, text="Choose Save Folder", command=choose_save_folder).pack(pady=5)
label_save_path = ttk.Label(root, text=f"Save path: {save_path}")
label_save_path.pack()

progress_bar = ttk.Progressbar(root, length=350, mode="determinate", bootstyle="info-striped")
progress_bar.pack(pady=10)

ttk.Button(root, text="Open SolidWorks", command=open_solidworks, bootstyle="warning").pack(fill=tk.X, padx=20, pady=5)
ttk.Button(root, text="Generate and Import", command=on_generate, bootstyle="success").pack(fill=tk.X, padx=20, pady=5)

root.mainloop()
