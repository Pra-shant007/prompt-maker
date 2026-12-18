@echo off
setlocal
cd /d "%~dp0"
set "v7=ad-prompt-ai\training\v7"
echo V7.1 Ad Prompt Studio
echo 1. Product photo and reference
echo 2. Browse Golden 100
echo 3. V7 training log
echo 4. Original V7 adapter
echo 5. V7 training files
echo 6. How to generate prompts
echo 7. Browse Ring 450
echo 8. V7.1 live dashboard
echo 9. V7.1 checkpoints and review
choice /c 123456789 /n /m "Choose 1-9 "
set "option=%errorlevel%"
if "%option%"=="1" start "" explorer.exe "%CD%\Product"
if "%option%"=="2" start "" "%v7%\Golden-100\Open.html"
if "%option%"=="3" start "" notepad.exe "%v7%\gold-01.log"
if "%option%"=="4" start "" explorer.exe "D:\Ad-Prompt-Studio-V7\gold-01\epoch-2"
if "%option%"=="5" start "" explorer.exe "%CD%\%v7%"
if "%option%"=="6" start "" notepad.exe "README.md"
if "%option%"=="7" start "" "%v7%\ring-library\Ring-450\Open.html"
if "%option%"=="8" call "Live V7.1.cmd"
if "%option%"=="9" start "" explorer.exe "D:\Ad-Prompt-Studio-V7\ring-71"
