#!/usr/bin/env bash
set -e
pytest -q tests/test_run_detection.py::test_run_mock
python run_detection.py --images images --output output --mock
