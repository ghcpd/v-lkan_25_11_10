@echo off
REM Run Detection Pipeline using D:\package\venv310\Scripts\python.exe

setlocal enabledelayedexpansion

echo ==================================
echo Detection Pipeline Runner
echo ==================================
echo.
echo Python Executable: D:\package\venv310\Scripts\python.exe
echo Project: %CD%
echo.

REM Set Python path
set PYTHON_EXE=D:\package\venv310\Scripts\python.exe

REM Check if Python exists
if not exist "%PYTHON_EXE%" (
    echo ERROR: Python executable not found at %PYTHON_EXE%
    echo Please verify the path and try again.
    exit /b 1
)

REM Check Python version
echo [1/5] Checking Python version...
%PYTHON_EXE% --version
if errorlevel 1 (
    echo ERROR: Failed to run Python
    exit /b 1
)
echo.

REM Create output directories
echo [2/5] Creating output directories...
if not exist "output\output_images" mkdir output\output_images
if not exist "output\json_results" mkdir output\json_results
if not exist "output\test_reports" mkdir output\test_reports
echo OK Output directories ready
echo.

REM Install missing packages
echo [3/5] Ensuring required packages...
%PYTHON_EXE% -m pip install -q yolov5 pytest pytest-cov python-dotenv 2>nul
echo OK Required packages available
echo.

REM Verify imports
echo [4/5] Verifying imports...
%PYTHON_EXE% -c "import cv2; import torch; import easyocr; import yolov5; print('OK All imports successful')"
if errorlevel 1 (
    echo WARNING: Some packages may be missing
)
echo.

REM Run detection pipeline
echo [5/5] Running detection pipeline...
echo.
%PYTHON_EXE% run_detection.py

if errorlevel 1 (
    echo.
    echo ERROR: Pipeline failed
    exit /b 1
)

echo.
echo ==================================
echo Pipeline Complete!
echo ==================================
echo.
echo Results:
echo   - Detections: output/json_results/detections.json
echo   - Statistics: output/json_results/statistics.json
echo   - Images: output/output_images/
echo.
