import subprocess
import time
import os

pythonw = r"C:\Python314\pythonw.exe"
server = r"c:\Users\bichu\Downloads\agrosense-ai\server.py"

# Try running with stdout/stderr piped to a file to capture error
err_log = r"c:\Users\bichu\Downloads\agrosense-ai\.debug_launch.log"
with open(err_log, "w") as f:
    p = subprocess.Popen([pythonw, server], stdout=f, stderr=f, cwd=r"c:\Users\bichu\Downloads\agrosense-ai")

time.sleep(2)
poll = p.poll()
print("Process returncode after 2s:", poll)
if poll is not None:
    with open(err_log, "r") as f:
        print("Captured error log:\n", f.read())
else:
    print("Process is running! PID:", p.pid)
    p.terminate()
