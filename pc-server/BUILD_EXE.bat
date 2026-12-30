@echo off
title Build RemoteMouseServer.exe
cd /d "%~dp0"

if not exist ".venv" (
    python -m venv .venv
)
call ".venv\Scripts\activate.bat"
pip install -q -r requirements.txt pyinstaller

echo [BUILD] Packaging standalone Windows EXE...
pyinstaller --onefile --name RemoteMouseServer --clean server.py

echo.
echo [DONE] EXE created at: dist\RemoteMouseServer.exe
pause
