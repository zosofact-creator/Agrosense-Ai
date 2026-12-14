import os
import winreg
import subprocess
import shutil

PROJECT_DIR = r"c:\Users\bichu\Downloads\agrosense-ai"
PYTHONW_PATH = r"C:\Python314\pythonw.exe"
SERVER_PATH = os.path.join(PROJECT_DIR, "server.py")
CMD_STRING = f'"{PYTHONW_PATH}" "{SERVER_PATH}"'

print("=== Setting up AgroSense AI Permanent Automation ===")

# 1. Add to Windows Registry Run Key (Runs automatically on Windows user login)
try:
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, "AgroSenseAI", 0, winreg.REG_SZ, CMD_STRING)
    print("[PASS] Windows Registry HKCU\\...\\Run key registered:", CMD_STRING)
except Exception as e:
    print("[FAIL] Registry registration error:", e)

# 2. Add to Windows Task Scheduler (Runs automatically at Windows Logon)
try:
    task_cmd = ["schtasks", "/Create", "/TN", "AgroSenseAI_Daemon", "/TR", CMD_STRING, "/SC", "ONLOGON", "/RL", "LIMITED", "/F"]
    res = subprocess.run(task_cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print("[PASS] Windows Task Scheduler registered: AgroSenseAI_Daemon")
    else:
        print("[INFO] Task Scheduler output:", res.stdout, res.stderr)
except Exception as e:
    print("[FAIL] Task Scheduler error:", e)

# 3. Update AgroSense_AutoStart.vbs in Startup folder with corrected CheckHealth
startup_dir = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup")
dest_startup_vbs = os.path.join(startup_dir, "AgroSense_AutoStart.vbs")
source_startup_vbs = os.path.join(PROJECT_DIR, "AgroSense_AutoStart.vbs")

vbs_autostart_content = f'''Option Explicit

Dim WshShell, fso, attempts, isHealthy, cmd

Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

Dim projectDir, pythonwPath
projectDir = "{PROJECT_DIR}"
WshShell.CurrentDirectory = projectDir

pythonwPath = "{PYTHONW_PATH}"

Function CheckHealth()
    CheckHealth = False
    On Error Resume Next
    Dim http
    Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
    http.Open "GET", "http://127.0.0.1:8080/api/health", False
    http.setTimeouts 800, 800, 800, 800
    http.Send ""
    If Err.Number = 0 Then
        If http.Status = 200 Then
            CheckHealth = True
        End If
    End If
    Set http = Nothing
    Err.Clear
    On Error GoTo 0
End Function

If CheckHealth() Then
    WScript.Quit 0
End If

cmd = """" & pythonwPath & """ """ & projectDir & "\\server.py"""
WshShell.Run cmd, 0, False

Set WshShell = Nothing
Set fso = Nothing
'''

with open(source_startup_vbs, "w", encoding="utf-8") as f:
    f.write(vbs_autostart_content)

shutil.copyfile(source_startup_vbs, dest_startup_vbs)
print(f"[PASS] Startup folder updated: {dest_startup_vbs}")

# 4. Update launch_app.vbs with corrected CheckHealth and open browser
vbs_launch_content = f'''Option Explicit

Dim WshShell, fso, attempts, isHealthy, cmd

Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

Dim projectDir, pythonwPath
projectDir = "{PROJECT_DIR}"
WshShell.CurrentDirectory = projectDir

pythonwPath = "{PYTHONW_PATH}"

Function CheckHealth()
    CheckHealth = False
    On Error Resume Next
    Dim http
    Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
    http.Open "GET", "http://127.0.0.1:8080/api/health", False
    http.setTimeouts 800, 800, 800, 800
    http.Send ""
    If Err.Number = 0 Then
        If http.Status = 200 Then
            CheckHealth = True
        End If
    End If
    Set http = Nothing
    Err.Clear
    On Error GoTo 0
End Function

isHealthy = CheckHealth()

If Not isHealthy Then
    cmd = """" & pythonwPath & """ """ & projectDir & "\\server.py"""
    WshShell.Run cmd, 0, False
    
    For attempts = 1 To 10
        WScript.Sleep 500
        If CheckHealth() Then
            isHealthy = True
            Exit For
        End If
    Next
End If

WshShell.Run "http://localhost:8080/pages/dashboard.html", 1, False

Set WshShell = Nothing
Set fso = Nothing
'''

source_launch_vbs = os.path.join(PROJECT_DIR, "launch_app.vbs")
with open(source_launch_vbs, "w", encoding="utf-8") as f:
    f.write(vbs_launch_content)

print(f"[PASS] Desktop launcher updated: {source_launch_vbs}")

# 5. Start the background server right now via Task Scheduler or direct pythonw
print("\nStarting the server daemon right now...")
subprocess.run(["schtasks", "/Run", "/TN", "AgroSenseAI_Daemon"])

print("\n=== Permanent Automation Setup Finished Successfully! ===")
