@echo off
REM Setup script for the detection pipeline on Windows

echo ==================================
echo Setting up Detection Pipeline
echo ==================================

REM Check Python version
echo [1/5] Checking Python version...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)

REM Create virtual environment
echo [2/5] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo OK Virtual environment created
) else (
    echo OK Virtual environment already exists
)

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo OK Virtual environment activated

REM Install dependencies
echo [4/5] Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo OK All dependencies installed

REM Create output directories
echo [5/5] Creating output directories...
if not exist "output\output_images" mkdir output\output_images
if not exist "output\json_results" mkdir output\json_results
if not exist "output\test_reports" mkdir output\test_reports
echo OK Output directories created

echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo To activate the virtual environment, run:
echo   venv\Scripts\activate.bat
echo.
echo To run the detection pipeline, use:
echo   python run_detection.py
echo.
echo To run tests, use:
echo   pytest tests/
echo.
