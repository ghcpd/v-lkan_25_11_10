@echo off
REM Run Tests using D:\package\venv310\Scripts\python.exe

setlocal enabledelayedexpansion

echo ==================================
echo Detection Pipeline Test Runner
echo ==================================
echo.

set PYTHON_EXE=D:\package\venv310\Scripts\python.exe

if not exist "%PYTHON_EXE%" (
    echo ERROR: Python executable not found at %PYTHON_EXE%
    exit /b 1
)

echo Python: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

REM Create directories
if not exist "output\test_reports" mkdir output\test_reports

REM Install test dependencies
echo Installing test dependencies...
%PYTHON_EXE% -m pip install -q pytest pytest-cov python-html-reporter 2>nul

echo.
echo [1/3] Running unit tests...
%PYTHON_EXE% -m pytest tests/ -v --tb=short
echo.

echo [2/3] Generating coverage report...
%PYTHON_EXE% -m pytest tests/ --cov=. --cov-report=html:output/test_reports/coverage_html 2>nul
echo.

echo [3/3] Running detection pipeline...
%PYTHON_EXE% run_detection.py

echo.
echo ==================================
echo Tests Complete!
echo ==================================
echo.
echo Reports:
echo   - Coverage: output/test_reports/coverage_html/index.html
echo   - Results: Check output/ folder
echo.
