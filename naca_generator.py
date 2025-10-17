# naca_generator.py

import numpy as np
import win32com.client
import time

def generate_naca(code, n_points, scale=1.0):
    """Generate NACA 4-digit airfoil coordinates scaled by 'scale'."""
    m = int(code[0]) / 100.0
    p = int(code[1]) / 10.0
    t = int(code[2:]) / 100.0

    beta = np.linspace(0, np.pi, n_points)
    x = (1 - np.cos(beta)) / 2

    yt = 5 * t * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x**2 +
                  0.2843 * x**3 - 0.1015 * x**4)

    yc = np.zeros_like(x)
    dyc_dx = np.zeros_like(x)

    for i in range(len(x)):
        if p != 0 and x[i] < p:
            yc[i] = m / p**2 * (2 * p * x[i] - x[i]**2)
            dyc_dx[i] = 2 * m / p**2 * (p - x[i])
        elif p != 0:
            yc[i] = m / (1 - p)**2 * ((1 - 2 * p) + 2 * p * x[i] - x[i]**2)
            dyc_dx[i] = 2 * m / (1 - p)**2 * (p - x[i])
        else:
            yc[i] = 0
            dyc_dx[i] = 0

    theta = np.arctan(dyc_dx)
    xu = x - yt * np.sin(theta)
    yu = yc + yt * np.cos(theta)
    xl = x + yt * np.sin(theta)
    yl = yc - yt * np.cos(theta)

    x_all = np.concatenate([xu, xl[::-1]]) * scale
    y_all = np.concatenate([yu, yl[::-1]]) * scale
    z_all = np.zeros_like(x_all)
    return x_all, y_all, z_all

def save_coordinates(filepath, x, y, z):
    """Save the coordinates to a CSV file."""
    np.savetxt(filepath,
               np.column_stack([x, y, z]),
               delimiter=",",
               fmt="%.6f",
               header="x,y,z",
               comments="")

def connect_to_solidworks():
    """Connect to SolidWorks and open or create a new part document."""
    sw_app = win32com.client.Dispatch("SldWorks.Application")
    part = sw_app.ActiveDoc
    if part is None:
        sw_app.NewPart()
        time.sleep(1)
        part = sw_app.ActiveDoc
    return sw_app, part

def insert_curve(part, x, y, z, progress_callback=None):
    """Insert curve points into the active SolidWorks part document."""
    total = len(x)
    part.InsertCurveFileBegin()
    for i, (xi, yi, zi) in enumerate(zip(x, y, z)):
        part.InsertCurveFilePoint(xi, yi, zi)
        if progress_callback and i % 10 == 0:
            progress_callback(int((i / total) * 100))
    part.InsertCurveFileEnd
    if progress_callback:
        progress_callback(100)

def generate_and_import(code, n_points, scale, save_path, progress_callback=None):
    """Generate the NACA profile, save it, and import it into SolidWorks."""
    x, y, z = generate_naca(code, n_points, scale)
    save_coordinates(save_path, x, y, z)
    swApp, Part = connect_to_solidworks()
    insert_curve(Part, x, y, z, progress_callback)
    swApp = None
    Part = None
    time.sleep(0.5)
