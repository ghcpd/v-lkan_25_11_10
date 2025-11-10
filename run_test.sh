#!/usr/bin/env bash
set -e
python detector.py --images_dir images --output_dir output --person_threshold 0.3 --banner_threshold 0.2
echo "Run complete. Output saved to output/"
