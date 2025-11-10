# People and Banner Detection

This project detects people and textual banners/signs in images and outputs JSON results and annotated images.

Quick start (mock mode, no heavy dependencies required):

  python run_detection.py --images images --output output --mock

To run full detection (requires OpenCV and Tesseract OCR):

  pip install -r requirements.txt
  # ensure tesseract is installed on your system and on PATH
  python run_detection.py --images images --output output

There is a Dockerfile included to create a reproducible environment.
# v-lkan_25_11_10