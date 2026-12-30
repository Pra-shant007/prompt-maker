@echo off
setlocal
cd /d "%~dp0"
title Nightfall 4.1 Preview - Story Studio
if not exist "..\Nightfall4\.nightfall\ready.json" (
 echo Run Nightfall4\INSTALL.cmd first. Keep both folders together.
 pause
 exit /b 1
)
"..\Nightfall4\.nightfall\python\python.exe" -B -X utf8 -u "launch.py"
if errorlevel 1 pause
