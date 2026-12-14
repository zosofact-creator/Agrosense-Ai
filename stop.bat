@echo off
title AgroSense AI - Stop Server
echo.
echo ========================================================
echo   Stopping AgroSense Server on port 8080...
echo ========================================================
powershell -Command "$p = (Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue).OwningProcess; if ($p) { Stop-Process -Id $p -Force; Write-Host '  [OK] Server process stopped.' } else { Write-Host '  [INFO] No server was running on port 8080.' }"
echo ========================================================
echo   Done.
pause
