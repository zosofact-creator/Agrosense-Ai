"""Windows only: start AgroSense AI at sign-in and put a shortcut on the desktop.

Run once:  python scripts/windows/install_automation.py
Undo:      delete AgroSense_AutoStart.vbs from the Startup folder and the desktop shortcut.
"""

import os
import subprocess

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STARTUP_DIR = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup")
DESKTOP_DIR = os.path.expanduser(r"~\OneDrive\Desktop")
if not os.path.exists(DESKTOP_DIR):
    DESKTOP_DIR = os.path.expanduser(r"~\Desktop")

# 1. Install AutoStart script in Windows Startup Folder
startup_dest = os.path.join(STARTUP_DIR, "AgroSense_AutoStart.vbs")
source_autostart = os.path.join(PROJECT_DIR, "scripts", "windows", "AgroSense_AutoStart.vbs")
with open(source_autostart, encoding="utf-8") as f:
    autostart = f.read().replace("__PROJECT_DIR__", PROJECT_DIR)
with open(startup_dest, "w", encoding="mbcs") as f:
    f.write(autostart)
print(f"[OK] AutoStart installed to: {startup_dest} (Exists: {os.path.exists(startup_dest)})")

# 2. Create Desktop Shortcut using VBS script helper
shortcut_path = os.path.join(DESKTOP_DIR, "AgroSense AI.lnk")
vbs_helper = f'''
Set WshShell = CreateObject("WScript.Shell")
Set shortcut = WshShell.CreateShortcut("{shortcut_path}")
shortcut.TargetPath = "wscript.exe"
shortcut.Arguments = """{os.path.join(PROJECT_DIR, 'launch_app.vbs')}"""
shortcut.WorkingDirectory = "{PROJECT_DIR}"
shortcut.IconLocation = "{os.path.join(PROJECT_DIR, 'assets', 'icons', 'app.ico')}, 0"
shortcut.Description = "AgroSense AI - Har Fasal Mein Saath"
shortcut.Save
'''

temp_vbs = os.path.join(PROJECT_DIR, ".make_shortcut.vbs")
with open(temp_vbs, "w", encoding="utf-8") as f:
    f.write(vbs_helper)

subprocess.run(["cscript.exe", "//Nologo", temp_vbs], check=True)
if os.path.exists(temp_vbs):
    os.remove(temp_vbs)

print(f"[OK] Desktop Shortcut created: {shortcut_path} (Exists: {os.path.exists(shortcut_path)})")
