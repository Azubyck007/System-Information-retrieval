
import os
import platform
import uuid
import subprocess
import csv
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import qrcode
import webbrowser

# ----------- System Info Collector -------------
def get_system_info():
    def run_cmd(cmd):
        try:
            output = subprocess.check_output(cmd, shell=True, universal_newlines=True)
            return output.strip()
        except:
            return "N/A"

    # RAM detection (cross-platform fallback)
    try:
        import psutil
        ram = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    except:
        try:
            if hasattr(os, 'sysconf'):
                ram = round(os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / (1024. ** 3), 2)
            else:
                ram = "N/A"
        except:
            ram = "N/A"

    model_output = run_cmd('wmic computersystem get model')
    model_lines = model_output.splitlines()
    model = model_lines[1].strip() if len(model_lines) > 1 and model_lines[1].strip() else "Unknown"

    drive_output = run_cmd('powershell -Command "Get-PhysicalDisk | Select-Object MediaType"')
    drive_lines = drive_output.splitlines()
    drive = "Unknown"
    for line in drive_lines:
        if "SSD" in line or "HDD" in line:
            drive = line.strip()
            break

    touch_output = run_cmd('powershell -Command "Get-PnpDevice -FriendlyName *Touch* | Select-Object Status"')
    touch = "Y" if "OK" in touch_output else "N"

    system_info = {
        "ComputerName": platform.node(),
        "OS": platform.system(),
        "OSVersion": platform.version(),
        "Processor": platform.processor(),
        "Model": model,
        "RAM (GB)": ram,
        "Drive": drive,
        "Touch": touch,
        "UUID": str(uuid.uuid1())
    }

    return system_info

# ----------- CSV Saver -------------
def save_system_info_csv(info):
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"{info['ComputerName']}-{timestamp}-systeminfo.csv"
    one_drive = os.environ.get("OneDrive")
    folder = os.path.join(one_drive, "SystemInfo") if one_drive else os.path.join(os.getcwd(), "SystemInfo")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)

    with open(path, 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=info.keys())
        writer.writeheader()
        writer.writerow(info)

    return path, filename

# ----------- QR Generator -------------
def generate_qr():
    tag = entry_tag.get().strip()
    if not tag:
        messagebox.showwarning("Input Needed", "Please enter an Asset Tag.")
        return

    qr_text = f"Asset Tag: {tag}\nVisit techcharity.org/setup"
    qr = qrcode.make(qr_text)

    qr_folder = os.path.join(os.getcwd(), "qr_codes")
    os.makedirs(qr_folder, exist_ok=True)
    qr_path = os.path.join(qr_folder, f"{tag}_qr.png")
    qr.save(qr_path)

    webbrowser.open(qr_path)  # Open the QR image
    messagebox.showinfo("QR Code Generated", f"Saved at:\n{qr_path}")

# ----------- Main Function -------------
def scan_and_save():
    info = get_system_info()
    path, name = save_system_info_csv(info)
    messagebox.showinfo("System Info Saved", f"Report saved as:\n{name}")

# ----------- GUI Setup -------------
window = tk.Tk()
window.title("TechCharity Laptop Manager")
window.geometry("400x280")

tk.Button(window, text="Scan & Save System Info", command=scan_and_save).pack(pady=20)
tk.Label(window, text="Generate QR for Asset Tag:").pack()
entry_tag = tk.Entry(window, width=30)
entry_tag.pack(pady=5)
tk.Button(window, text="Generate QR Code", command=generate_qr).pack(pady=20)

window.mainloop()
