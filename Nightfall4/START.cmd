@echo off
setlocal
cd /d "%~dp0"
title Nightfall 4.0 - Jewellery Studio
if not exist ".nightfall\ready.json" (
 echo Extract the ZIP first. Double-click INSTALL.cmd to set up Nightfall.
 pause
 exit /b 1
)
".nightfall\python\python.exe" -B -X utf8 -u "app\main.py"
if errorlevel 1 pause
