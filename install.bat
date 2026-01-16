@echo off
REM Prospector Installation Script for Windows
REM Run this to set up the complete environment

echo ====================================================
echo    PROSPECTOR - Installation Script
echo ====================================================
echo.

REM Check Python installation
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

REM Create virtual environment
echo [2/5] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    echo Virtual environment created successfully!
)
echo.

REM Activate virtual environment and install dependencies
echo [3/5] Installing dependencies...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

REM Run setup script
echo [4/5] Running setup script...
python setup.py
if errorlevel 1 (
    echo ERROR: Setup failed.
    pause
    exit /b 1
)
echo.

REM Create sample data
echo [5/5] Creating sample data...
python main.py create-sample
echo.

echo ====================================================
echo    Installation Complete!
echo ====================================================
echo.
echo Next steps:
echo   1. Activate environment: venv\Scripts\activate
echo   2. View app info: python main.py info
echo   3. Test validation: python main.py validate data/input/sample_companies.csv
echo   4. Read QUICKSTART.md for detailed usage
echo.
pause
