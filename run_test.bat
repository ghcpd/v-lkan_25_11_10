@echo off
REM Quick test runner for Windows
REM Usage: run_test.bat [OPTIONAL: test_file]

setlocal enabledelayedexpansion

echo ==================================
echo Running Detection Pipeline Tests
echo ==================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found
    echo Please run setup.bat first
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run tests
echo [1/3] Running unit tests...
if "%1"=="" (
    pytest tests/ -v --tb=short
) else (
    pytest %1 -v --tb=short
)

if errorlevel 1 (
    echo ERROR: Tests failed
    exit /b 1
)

echo.
echo [2/3] Running detection pipeline...
python run_detection.py

if errorlevel 1 (
    echo ERROR: Pipeline failed
    exit /b 1
)

echo.
echo [3/3] Generating test report...
if not exist "output\test_reports" mkdir output\test_reports
pytest tests/ -v --html=output/test_reports/report.html --self-contained-html 2>nul
echo OK Test report generated

echo.
echo ==================================
echo All Tests Complete!
echo ==================================
echo.
echo Results:
echo   - Detections: output/json_results/detections.json
echo   - Statistics: output/json_results/statistics.json
echo   - Annotated Images: output/output_images/
echo   - Test Report: output/test_reports/report.html
echo.
