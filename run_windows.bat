@echo off
REM Chatbot System - Windows Startup Script

echo ================================
echo AI Chatbot System - Startup
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo [1/4] Checking virtual environment...
if not exist "venv" (
    echo [2/4] Creating virtual environment...
    python -m venv venv
) else (
    echo [2/4] Virtual environment exists
)

echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [4/4] Installing/verifying dependencies...
pip install -r requirements.txt >nul 2>&1

echo.
echo ================================
echo Starting Chatbot Server...
echo ================================
echo.
echo Note: First run may take 30 seconds to load AI model...
echo.

REM Run the Flask server
python app.py

pause
