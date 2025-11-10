#!/bin/bash
# Setup script for the detection pipeline on Linux/MacOS

set -e

echo "=================================="
echo "Setting up Detection Pipeline"
echo "=================================="

# Check Python version
echo "[1/5] Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
echo "[2/5] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "[3/5] Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo "[4/5] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ All dependencies installed"

# Create output directories
echo "[5/5] Creating output directories..."
mkdir -p output/output_images
mkdir -p output/json_results
mkdir -p output/test_reports
echo "✓ Output directories created"

echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the detection pipeline, use:"
echo "  python run_detection.py"
echo ""
echo "To run tests, use:"
echo "  pytest tests/"
echo ""
