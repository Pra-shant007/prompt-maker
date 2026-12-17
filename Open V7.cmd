@echo off
setlocal
cd /d "%~dp0"
set "v7=ad-prompt-ai\training\v7"
echo V7 Ad Prompt Studio
echo 1. Product photo and reference
echo 2. Browse Golden 100
echo 3. Training log
echo 4. Best trained adapter
echo 5. V7 training files
echo 6. How to generate prompts
choice /c 123456 /n /m "Choose 1-6 "
set "option=%errorlevel%"
if "%option%"=="1" start "" explorer.exe "%CD%\Product"
if "%option%"=="2" start "" "%v7%\Golden-100\Open.html"
if "%option%"=="3" start "" notepad.exe "%v7%\gold-01.log"
if "%option%"=="4" start "" explorer.exe "D:\Ad-Prompt-Studio-V7\gold-01\epoch-2"
if "%option%"=="5" start "" explorer.exe "%CD%\%v7%"
if "%option%"=="6" start "" notepad.exe "README.md"
