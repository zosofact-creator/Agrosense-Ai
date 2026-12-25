@echo off
title AgroSense AI - Public Demo Link (Cloudflare Tunnel)
cd /d "%~dp0..\.."
echo.
echo ========================================================
echo   AgroSense AI - Fast Public Demo Link
echo ========================================================
echo.

:: 1. Ensure AgroSense local server is running on port 8080
powershell -Command "$env:HTTP_PROXY=''; $env:HTTPS_PROXY=''; try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:8080/api/health' -TimeoutSec 2; if ($r.status -eq 'ok') { exit 0 } else { exit 1 } } catch { exit 1 }"
if %ERRORLEVEL% NEQ 0 (
    echo   Starting AgroSense Server on port 8080...
    start "AgroSense Server Daemon" /min python server.py
    timeout /t 4 /nobreak >nul
)

:: 2. Find cloudflared executable
set "CF_EXE=cloudflared"
where cloudflared >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    if exist "C:\Program Files (x86)\cloudflared\cloudflared.exe" (
        set "CF_EXE=C:\Program Files (x86)\cloudflared\cloudflared.exe"
    ) else if exist "C:\Program Files\cloudflared\cloudflared.exe" (
        set "CF_EXE=C:\Program Files\cloudflared\cloudflared.exe"
    )
)

echo   Creating your fast public HTTPS link...
echo   Look for the https://....trycloudflare.com link in the box below!
echo   Keep this window open while sharing the demo link.
echo ========================================================
echo.
"%CF_EXE%" tunnel --url http://127.0.0.1:8080 --protocol http2 --no-autoupdate
pause
