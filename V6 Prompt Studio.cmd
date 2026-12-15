@echo off
cd /d "%~dp0ad-prompt-ai\training\v5\director-v6"
chcp 65001 >nul
set "studio=cinema_cli.py"
if /i "%~1"=="story" set "studio=story_cli.py"
if /i "%~1"=="classic" set "studio=personal.py"
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" -B -u -X utf8 "%studio%"
pause
