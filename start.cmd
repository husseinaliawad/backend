@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
if not defined ADMIN_EMAIL set "ADMIN_EMAIL=admin@axiora.local"
if not defined ADMIN_PASSWORD set /p "ADMIN_PASSWORD=Enter admin password (at least 12 characters, first startup): "
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
