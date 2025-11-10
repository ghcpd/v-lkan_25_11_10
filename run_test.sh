#!/usr/bin/env bash
# Bash script to run detection on images and tests
set -e
python -m pip install -r requirements.txt
python run.py --input images --output output
pytest -q
echo "Tests complete"
