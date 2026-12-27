@echo off
setlocal
cd /d "%~dp0"
title Nightfall 2.0 - Local pilot
if not exist ".nightfall\ready.json" (
  echo Please run INSTALL.cmd first.
  pause
  exit /b 1
)
".nightfall\python\python.exe" -B -X utf8 -u Nightfall2\menu.py
if errorlevel 1 pause
