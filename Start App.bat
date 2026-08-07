@echo off
setlocal enabledelayedexpansion
title AI Markdown Studio - Launcher
echo ===================================================================
echo   AI Markdown Studio - Windows Launcher (Was made by Oleh Datsyk)
echo ===================================================================
echo.

REM --- Check Python is installed ---
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found on PATH.
    echo Please install Python 3.13+ from https://www.python.org/downloads/
    echo and make sure "Add python.exe to PATH" is checked during install.
    pause
    exit /b 1
)

REM --- Create virtual environment if missing ---
if not exist "venv\" (
    echo [1/4] Creating virtual environment...
    python -m venv venv
) else (
    echo [1/4] Virtual environment already exists, skipping.
)

REM --- Activate virtual environment ---
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

REM --- Install dependencies ---
echo [3/4] Installing dependencies (this may take a minute)...
python -m pip install --upgrade pip >nul
pip install -r requirements.txt

REM --- Verify .env exists ---
if not exist ".env" (
    echo.
    echo [WARNING] No .env file found. Copying .env.example to .env.
    copy .env.example .env >nul
    echo Please edit .env and add your API keys, then re-run this script.
)

REM --- Launch the application ---
echo [4/4] Starting AI Markdown Studio...
echo.
echo The app will be available at http://localhost:3003
echo Press CTRL+C to stop the server.
echo.
uvicorn app:app --host 0.0.0.0 --port 3003 --reload

pause
