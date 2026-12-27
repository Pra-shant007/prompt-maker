@echo off
setlocal
cd /d "%~dp0"
title Nightfall 2.0 - Local pilot
powershell.exe -NoProfile -Command "$p=(Get-Content README.md | Where-Object { $_ -like '$py =*' }).Split([char]39)[1]; if(!(Test-Path -LiteralPath $p)){ $p=(Get-ChildItem 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.*/dependencies/python/python.exe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName }; & $p -B -X utf8 -u Nightfall2/menu.py; exit $LASTEXITCODE"
if errorlevel 1 pause
