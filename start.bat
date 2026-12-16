@echo off
title Terminal Ping Pong
cd /d "%~dp0"

if not exist .venv\Scripts\activate.bat (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo Could not create .venv. Is Python 3.10+ installed and on PATH?
        pause
        exit /b 1
    )
)

call .venv\Scripts\activate.bat
python -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed.
    pause
    exit /b 1
)

mode con cols=100 lines=35
python main.py

pause
