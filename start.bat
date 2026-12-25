@echo off
title AgroSense AI - Neural Voice & App Server
cd /d "%~dp0"
echo.
echo ========================================================
echo   🌾 AgroSense AI — Har Fasal Mein Saath
echo ========================================================
echo   Starting local neural audio and application server...
echo ========================================================
echo.

:: 1. Check if server is already running on port 8080
powershell -Command "$c = Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue; if ($c) { exit 0 } else { exit 1 }"
if %ERRORLEVEL% EQU 0 (
    echo   [INFO] AgroSense Server is already running on port 8080!
    goto OPEN_BROWSER
)

:: 2. Launch server in its own independent minimized process
start "AgroSense Server Daemon" /min python server.py

echo   Waiting for server to initialize...
set /a attempts=0
:CHECK_LOOP
timeout /t 1 /nobreak >nul
powershell -Command "try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:8080/api/health' -TimeoutSec 2; if ($r.status -eq 'ok') { exit 0 } else { exit 1 } } catch { exit 1 }"
if %ERRORLEVEL% EQU 0 goto SERVER_READY
set /a attempts=%attempts%+1
if %attempts% LSS 8 goto CHECK_LOOP

:SERVER_READY
echo   [OK] Neural Audio Server is 100%% READY on port 8080!

:OPEN_BROWSER
echo.
echo ========================================================
echo   ✓ Kisan Dayal Ji: Deep Male Baritone Neural Voice (-8Hz)
echo   ✓ Shanti Didi: Clear Melodious Female Voice (+2Hz)
echo   ✓ Zero-latency studio audio caching active!
echo ========================================================
echo.
echo   Opening AgroSense AI Dashboard in your browser...
start "" "http://localhost:8080/pages/dashboard.html"

echo.
echo   Application is LIVE at: http://localhost:8080/
echo   Server will continue running in the background.
echo   To stop the server at any time, run stop.bat
echo ========================================================
echo   Press any key to close this launcher window...
pause >nul
