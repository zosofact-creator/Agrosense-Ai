import winreg
import os
import subprocess

# Check Registry Run Key
run_key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
try:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key_path, 0, winreg.KEY_READ) as key:
        num_values = winreg.QueryInfoKey(key)[1]
        print(f"HKCU Run key has {num_values} entries:")
        for i in range(num_values):
            val_name, val_data, _ = winreg.EnumValue(key, i)
            print(f"  - {val_name}: {val_data}")
except Exception as e:
    print(f"Error reading HKCU Run key: {e}")

# Check Startup Folder
startup_folder = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup")
print(f"\nStartup folder ({startup_folder}):")
for item in os.listdir(startup_folder):
    print(f"  - {item}")

# Check Task Scheduler for AgroSense
p = subprocess.run(["schtasks", "/Query", "/TN", "AgroSense_AutoStart", "/FO", "LIST"], capture_output=True, text=True)
print("\nTask Scheduler status:")
if p.returncode == 0:
    print(p.stdout)
else:
    print("No Task Scheduler task registered.")
