@echo off
title Terminal Ping Pong
mode con cols=100 lines=35

if not exist .venv (
    echo .venv not found!
    echo Please create a virtual environment:
    echo python -m venv .venv
    pause
    exit /b
)

call .venv\Scripts\activate.bat
pip install -r requirements.txt >nul 2>&1
python main.py

pause