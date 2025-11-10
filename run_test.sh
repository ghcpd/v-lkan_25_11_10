#!/bin/bash
# Quick test runner for Linux/MacOS
# Usage: ./run_test.sh [OPTIONAL: test_file]

set -e

echo "=================================="
echo "Running Detection Pipeline Tests"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found"
    echo "Please run setup.sh first"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Run tests
echo "[1/3] Running unit tests..."
if [ -z "$1" ]; then
    pytest tests/ -v --tb=short
else
    pytest "$1" -v --tb=short
fi

echo ""
echo "[2/3] Running detection pipeline..."
python run_detection.py

echo ""
echo "[3/3] Generating test report..."
mkdir -p output/test_reports
pytest tests/ -v --html=output/test_reports/report.html --self-contained-html 2>/dev/null || true

echo ""
echo "=================================="
echo "All Tests Complete!"
echo "=================================="
echo ""
echo "Results:"
echo "  - Detections: output/json_results/detections.json"
echo "  - Statistics: output/json_results/statistics.json"
echo "  - Annotated Images: output/output_images/"
echo "  - Test Report: output/test_reports/report.html"
echo ""
