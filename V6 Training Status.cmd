@echo off
cd /d "%~dp0ad-prompt-ai\training\v5\director-v6"
powershell.exe -NoProfile -Command "$s=Get-Content -LiteralPath status.json -Raw | ConvertFrom-Json; $s | Select-Object phase,updated,deadline,selected,parameters | Format-List; $s.progress; if(Get-Process -Id $s.pid -ErrorAction SilentlyContinue){'Worker active'}else{'Worker exited'}; Get-Content training.log -Tail 6; Get-Content error.log -Tail 5"
pause
