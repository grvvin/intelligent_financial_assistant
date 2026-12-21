@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found.
    echo First create it with: python -m venv venv
    echo Then install dependencies with: python -m pip install -r requirements.txt
    pause
    exit /b 1
)
"venv\Scripts\python.exe" finance_agent.py
pause
