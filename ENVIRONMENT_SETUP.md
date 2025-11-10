# Setup Guide Using Existing Python Environment

## Environment Information

**Python Executable**: `D:\package\venv310\Scripts\python.exe`  
**Python Version**: 3.10.17 (64-bit)  
**Environment**: Virtual Environment  
**Status**: ✅ Ready to use

## Already Installed Packages

The following key packages are already available:

```
✅ opencv-python              4.7.0.68
✅ opencv-python-headless     4.11.0.86
✅ torch                       2.9.0
✅ torchvision                 0.24.0
✅ easyocr                     1.7.2
✅ numpy                       1.23.5
✅ pandas                      2.2.3
```

## Setup Instructions

### Option 1: Use Existing Environment (Recommended)

Since you already have a working Python environment at `D:\package\venv310`, you can use it directly:

#### Step 1: Install Additional Required Packages

```cmd
D:\package\venv310\Scripts\python.exe -m pip install --upgrade pip
D:\package\venv310\Scripts\python.exe -m pip install -r requirements.txt
```

#### Step 2: Verify Installation

```cmd
D:\package\venv310\Scripts\python.exe -c "import yolov5; import easyocr; import cv2; print('✓ All dependencies available')"
```

#### Step 3: Create a Batch File for Easy Execution

Create `run_with_env.bat` in the project root:

```batch
@echo off
REM Use existing Python environment
D:\package\venv310\Scripts\python.exe run_detection.py
```

Then run with:
```cmd
run_with_env.bat
```

### Option 2: Set Environment Variable (Permanent)

Add Python path to your system:

```cmd
setx PYTHON_EXE D:\package\venv310\Scripts\python.exe
```

Then use in scripts:
```cmd
%PYTHON_EXE% run_detection.py
```

### Option 3: Create Local Virtual Environment

If you prefer a local environment in the project:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python run_detection.py
```

## Quick Start with Existing Environment

### 1. Test the Environment

```cmd
cd d:\Downloads\1\v-lkan_25_11_10
D:\package\venv310\Scripts\python.exe run_detection.py
```

### 2. Run Tests

```cmd
D:\package\venv310\Scripts\python.exe -m pytest tests/ -v
```

### 3. Check Detection

```cmd
D:\package\venv310\Scripts\python.exe -c "from detection_pipeline import DetectionPipeline; print('✓ Pipeline ready')"
```

## Complete Setup Script (Using Existing Environment)

Create `quick_setup.bat`:

```batch
@echo off
echo ================================
echo Quick Setup - Using Existing Env
echo ================================
echo.

set PYTHON_EXE=D:\package\venv310\Scripts\python.exe

echo [1/4] Checking Python version...
%PYTHON_EXE% --version

echo [2/4] Installing missing packages...
%PYTHON_EXE% -m pip install -q yolov5 pytest pytest-cov python-dotenv

echo [3/4] Creating output directories...
if not exist "output\output_images" mkdir output\output_images
if not exist "output\json_results" mkdir output\json_results
if not exist "output\test_reports" mkdir output\test_reports

echo [4/4] Testing import...
%PYTHON_EXE% -c "import yolov5; import easyocr; import cv2; print('✓ Ready to use!')"

echo.
echo ================================
echo Setup Complete!
echo ================================
echo.
echo Run detection with:
echo   D:\package\venv310\Scripts\python.exe run_detection.py
echo.
echo Or create a shortcut batch file:
echo   @echo off
echo   D:\package\venv310\Scripts\python.exe %%1
echo.
```

## Integration with VS Code

### Option 1: Select Python Interpreter

1. Open VS Code
2. Press `Ctrl+Shift+P`
3. Type "Python: Select Interpreter"
4. Choose "Enter interpreter path..."
5. Paste: `D:\package\venv310\Scripts\python.exe`

### Option 2: Create Launch Configuration

Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Detection Pipeline",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/run_detection.py",
            "console": "integratedTerminal",
            "justMyCode": true,
            "python": "D:\\package\\venv310\\Scripts\\python.exe"
        },
        {
            "name": "Run Tests",
            "type": "python",
            "request": "launch",
            "module": "pytest",
            "args": ["tests/", "-v"],
            "console": "integratedTerminal",
            "python": "D:\\package\\venv310\\Scripts\\python.exe"
        }
    ]
}
```

## Environment Variables Configuration

### Permanent Setup (Optional)

1. Open System Properties
2. Click "Environment Variables"
3. Click "New" under System variables
4. Variable name: `PYTHON_DETECTION`
5. Variable value: `D:\package\venv310\Scripts\python.exe`

Then use in batch files:
```batch
%PYTHON_DETECTION% run_detection.py
```

## Troubleshooting

### Issue: Module Not Found

**Solution**: Install missing packages:
```cmd
D:\package\venv310\Scripts\python.exe -m pip install yolov5 pytest pytest-cov
```

### Issue: Models Not Downloading

**Solution**: Pre-download models:
```cmd
D:\package\venv310\Scripts\python.exe -c "import yolov5; yolov5.load('yolov5s')"
```

### Issue: Permission Denied

**Solution**: Run Command Prompt as Administrator

## Verification Checklist

Before running detection, verify:

- [ ] Python executable works: `D:\package\venv310\Scripts\python.exe --version`
- [ ] Required packages installed: Run commands below
- [ ] Output directories created: Check `output/` folder
- [ ] Images in place: Check `images/` folder

### Verification Commands

```cmd
REM Check Python
D:\package\venv310\Scripts\python.exe --version

REM Check packages
D:\package\venv310\Scripts\python.exe -c "import cv2, torch, easyocr; print('✓ All OK')"

REM Check pipeline
D:\package\venv310\Scripts\python.exe -c "from detection_pipeline import DetectionPipeline; print('✓ Pipeline OK')"
```

## One-Line Setup

Fast setup using existing environment:

```cmd
cd d:\Downloads\1\v-lkan_25_11_10 && D:\package\venv310\Scripts\python.exe -m pip install -q yolov5 pytest pytest-cov && mkdir output\output_images output\json_results output\test_reports 2>nul && echo Setup complete!
```

## Common Commands with Existing Environment

```cmd
REM Run detection
D:\package\venv310\Scripts\python.exe run_detection.py

REM Run tests
D:\package\venv310\Scripts\python.exe -m pytest tests/ -v

REM Run single test
D:\package\venv310\Scripts\python.exe -m pytest tests/test_detection.py::TestDetectionPipeline::test_pipeline_initialization -v

REM Check coverage
D:\package\venv310\Scripts\python.exe -m pytest tests/ --cov=. --cov-report=html

REM Install specific package
D:\package\venv310\Scripts\python.exe -m pip install <package_name>

REM List installed packages
D:\package\venv310\Scripts\python.exe -m pip list

REM Update pip
D:\package\venv310\Scripts\python.exe -m pip install --upgrade pip
```

## Alternative: Create Alias Batch Files

For easier access, create these batch files in the project root:

### `python.bat`
```batch
@echo off
D:\package\venv310\Scripts\python.exe %*
```

Then use: `python run_detection.py`

### `pytest.bat`
```batch
@echo off
D:\package\venv310\Scripts\python.exe -m pytest %*
```

Then use: `pytest tests/ -v`

## Next Steps

1. ✅ Verify Python: `D:\package\venv310\Scripts\python.exe --version`
2. ✅ Install packages: Run quick setup script
3. ✅ Test pipeline: `D:\package\venv310\Scripts\python.exe run_detection.py`
4. ✅ Run tests: `D:\package\venv310\Scripts\python.exe -m pytest tests/ -v`
5. ✅ Check results: View `output/json_results/detections.json`

---

**Environment Ready**: ✅ Yes  
**Python Version**: 3.10.17  
**Key Packages**: All installed  
**Status**: Ready to run
