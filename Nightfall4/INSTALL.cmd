@echo off
setlocal
cd /d "%~dp0"
title Nightfall 4.0 - Setup
echo Nightfall 4.0   /   Private Windows x64 setup
echo Installs Python, llama.cpp and image libraries inside this folder.
echo Downloads verified Qwen model files if not already available.
echo Allow 15 GB free. No data is uploaded. Close START before setup.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\bootstrap.ps1"
if errorlevel 1 (
 echo Setup incomplete. Read the error above. Reopen INSTALL to resume.
 echo For incompatible GPU drivers, open INSTALL-CPU instead.
 pause
 exit /b 1
)
echo Ready. Open START.cmd to create prompts offline.
pause
