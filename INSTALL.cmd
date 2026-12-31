@echo off
setlocal
cd /d "%~dp0"
title KISSA Studio 5.1 - Windows setup
if not exist "Kissa5\setup.ps1" (
 echo Extract the entire ZIP first and open INSTALL.cmd from the extracted folder.
 pause
 exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Kissa5\setup.ps1"
if errorlevel 1 (
 echo Setup incomplete. Check the message above, then run INSTALL.cmd again.
 pause
 exit /b 1
)
pause
