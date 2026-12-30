@echo off
title Remote Mouse Pro — Windows PC Server
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed. Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

if not exist ".venv" (
    echo [SETUP] Creating virtual environment...
    python -m venv .venv
)

call ".venv\Scripts\activate.bat"

echo [SETUP] Checking dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo [START] Launching Remote Mouse Pro Server...
python server.py
pause
