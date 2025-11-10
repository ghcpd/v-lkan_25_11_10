"""Configuration for the detection pipeline."""
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent
INPUT_IMAGE_DIR = BASE_DIR / "images"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_IMAGES_DIR = OUTPUT_DIR / "output_images"
OUTPUT_JSON_DIR = OUTPUT_DIR / "json_results"
TEST_REPORT_DIR = OUTPUT_DIR / "test_reports"

# Create output directories
OUTPUT_DIR.mkdir(exist_ok=True)
OUTPUT_IMAGES_DIR.mkdir(exist_ok=True)
OUTPUT_JSON_DIR.mkdir(exist_ok=True)
TEST_REPORT_DIR.mkdir(exist_ok=True)

# Detection Model Configuration
YOLO_MODEL = "yolov5s"  # Small YOLOv5 model (faster, good for general use)
YOLO_CONFIDENCE_THRESHOLD = 0.5
YOLO_PERSON_CLASS_ID = 0  # COCO dataset person class

# OCR Configuration
OCR_LANGUAGE = "en"
TEXT_CONFIDENCE_THRESHOLD = 0.3

# Image Processing
SUPPORTED_IMAGE_FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}
MAX_IMAGE_SIZE = (4096, 4096)  # Resize if larger
MIN_IMAGE_SIZE = (100, 100)

# Visualization
BBOX_PERSON_COLOR = (0, 255, 0)  # Green for people
BBOX_BANNER_COLOR = (0, 0, 255)  # Red for banners/text
BBOX_THICKNESS = 2
TEXT_FONT_SCALE = 0.5
TEXT_THICKNESS = 1
TEXT_BACKGROUND_COLOR = (255, 255, 255)

# Performance
BATCH_SIZE = 1
NUM_WORKERS = 0
DEVICE = "cpu"  # Change to "cuda" if GPU available

# Logging
VERBOSE = True
LOG_CORRUPT_IMAGES = True
