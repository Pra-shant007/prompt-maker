@echo off
setlocal
cd /d "%~dp0"
title Nightfall 2.0 - Setup
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "Nightfall2\bootstrap.ps1"
if errorlevel 1 (
  echo Setup incomplete. Fix the error above and run INSTALL.cmd again.
  pause
  exit /b 1
)
echo Nightfall is ready. Use START.cmd to launch offline.
pause
