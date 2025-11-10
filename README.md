# Image People and Banner Detector

This repository contains a simple Python pipeline to detect human figures and textual banners/signs in images.

Features:
- Detect people using YOLOv8
- Detect text regions and extract text using EasyOCR
- Annotate images with bounding boxes and overlay text
- Save JSON per image and summary statistics
- Configurable thresholds and reproducible environment

Usage
-----
- Create a virtual environment and install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
- Run on the sample images:
```bash
python detector.py --images_dir images --output_dir output
```

The results are saved in `output/json/` and annotated images in `output/annotated_images/` and `output/output_images/`.

CLI options of note:
- --person_threshold FLOAT (default 0.5) — minimum confidence for person detection
- --banner_threshold FLOAT (default 0.4) — minimum confidence for OCR/text detections
- --max_dim INT (default 1024) — max dimension to resize large images for performance

Windows (cmd.exe) example:
```
run_test.bat
```

Unix example:
```
./run_test.sh
```

Run tests:
```bash
pytest -q
```
# v-lkan_25_11_10