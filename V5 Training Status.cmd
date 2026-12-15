@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0ad-prompt-ai\training\v5\status.ps1"
if errorlevel 1 pause
