"""Shared settings for the manual browser checks.

Every value can be overridden with an environment variable, so the scripts run on
any computer and not only on the one they were written on.
"""

import os
import shutil
import tempfile

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_CHROME_CANDIDATES = (
    os.environ.get("CHROME_PATH", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)
CHROME_PATH = next((p for p in _CHROME_CANDIDATES if p and os.path.exists(p)), "google-chrome")

# Screenshots and reports. The folder is ignored by git.
ARTIFACT_DIR = os.environ.get("ARTIFACT_DIR", os.path.join(ROOT_DIR, "scratch", "manual-checks"))
os.makedirs(ARTIFACT_DIR, exist_ok=True)

# Throwaway Chrome profiles.
TEMP_DIR = tempfile.gettempdir()
