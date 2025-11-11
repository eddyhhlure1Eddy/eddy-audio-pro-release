@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ===============================================================================
echo  EDDY Audio Analysis Pro
echo  Copyright (c) 2025 EDDY. All rights reserved.
echo ===============================================================================
echo.

py gui.py

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start application
    echo Please make sure Python 3.13 is installed and dependencies are installed:
    echo   py -m pip install -r requirements.txt
    pause
)
