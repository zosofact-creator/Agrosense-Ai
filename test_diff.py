import subprocess
import time

print("1. Testing python.exe server.py...")
p1 = subprocess.Popen(["C:\\Python314\\python.exe", "server.py"], cwd=r"c:\Users\bichu\Downloads\agrosense-ai")
time.sleep(1.5)
print("p1 poll:", p1.poll())
p1.terminate()

print("\n2. Testing pythonw.exe server.py...")
p2 = subprocess.Popen(["C:\\Python314\\pythonw.exe", "server.py"], cwd=r"c:\Users\bichu\Downloads\agrosense-ai")
time.sleep(1.5)
print("p2 poll:", p2.poll())
p2.terminate()
