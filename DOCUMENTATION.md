# Detection Pipeline - Complete Documentation

## Overview

This is a comprehensive computer vision pipeline for detecting humans and textual content (banners, signs) in images. The system uses:

- **Person Detection**: YOLOv5 (You Only Look Once v5) for real-time object detection
- **Text Detection & OCR**: EasyOCR for optical character recognition and text extraction
- **Visualization**: OpenCV for annotating detected objects

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Architecture](#architecture)
4. [Configuration](#configuration)
5. [Usage](#usage)
6. [Output Format](#output-format)
7. [Testing](#testing)
8. [Docker Deployment](#docker-deployment)
9. [Performance Tuning](#performance-tuning)
10. [Troubleshooting](#troubleshooting)

---

## Installation

### Requirements
- Python 3.8+
- pip or conda
- ~5GB free disk space (for model downloads)

### Setup on Windows

1. Clone the repository:
```bash
git clone <repository-url>
cd v-lkan_25_11_10
```

2. Run the setup script:
```bash
setup.bat
```

3. Activate the virtual environment:
```bash
venv\Scripts\activate.bat
```

### Setup on Linux/MacOS

1. Clone the repository:
```bash
git clone <repository-url>
cd v-lkan_25_11_10
```

2. Make the setup script executable and run it:
```bash
chmod +x setup.sh
./setup.sh
```

3. Activate the virtual environment:
```bash
source venv/bin/activate
```

### Manual Installation

If the setup scripts don't work, install dependencies manually:

```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

---

## Quick Start

### Basic Usage

```bash
# Run the complete detection pipeline
python run_detection.py
```

This will:
1. Load all images from the `images/` directory
2. Detect people using YOLOv5
3. Detect and extract text using EasyOCR
4. Generate annotated images with bounding boxes
5. Export results to JSON files
6. Generate statistics

### Results

After running, check:
- **Annotated Images**: `output/output_images/annotated_*.jpg`
- **Detection Results**: `output/json_results/detections.json`
- **Statistics**: `output/json_results/statistics.json`

---

## Architecture

### Module Structure

```
project/
├── detection_pipeline.py    # Main detection logic
├── visualizer.py            # Image annotation module
├── run_detection.py         # Main entry point
├── config.py                # Configuration settings
├── test_report_template.py  # Test reporting
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose config
├── setup.sh / setup.bat     # Setup scripts
├── run_test.sh / run_test.bat # Test runner scripts
├── images/                  # Input images directory
├── output/
│   ├── output_images/       # Annotated images
│   ├── json_results/        # JSON outputs
│   └── test_reports/        # Test reports
└── tests/                   # Unit and integration tests
    ├── test_detection.py
    ├── conftest.py
    └── __init__.py
```

### Detection Pipeline Flow

```
Input Images (images/)
    ↓
[Load & Validate]
    ↓
[Person Detection - YOLO]  ──→ Confidence Score
    ↓
[Text Detection - OCR]     ──→ Bounding Box + Text
    ↓
[Generate Statistics]
    ↓
[Visualize & Annotate]
    ↓
Output (output/):
├── detections.json
├── statistics.json
└── annotated_images/
```

---

## Configuration

Edit `config.py` to customize:

### Detection Models
```python
YOLO_MODEL = "yolov5s"           # Model size: nano, small, medium, large, xlarge
YOLO_CONFIDENCE_THRESHOLD = 0.5  # Min confidence for detections (0.0-1.0)
OCR_LANGUAGE = "en"              # OCR language
TEXT_CONFIDENCE_THRESHOLD = 0.3  # Min text confidence
```

### Performance
```python
DEVICE = "cpu"        # Use "cuda" for GPU acceleration
BATCH_SIZE = 1
NUM_WORKERS = 0
```

### Image Processing
```python
MAX_IMAGE_SIZE = (4096, 4096)    # Auto-downscale if larger
MIN_IMAGE_SIZE = (100, 100)      # Skip images smaller than this
```

### Visualization
```python
BBOX_PERSON_COLOR = (0, 255, 0)   # Green for people
BBOX_BANNER_COLOR = (0, 0, 255)   # Red for text
BBOX_THICKNESS = 2
```

---

## Usage

### Running Detection

```python
from detection_pipeline import DetectionPipeline
from visualizer import ImageAnnotator

# Initialize pipeline
pipeline = DetectionPipeline(yolo_model="yolov5s", ocr_language="en")

# Process all images
results, image_arrays, stats = pipeline.process_all_images()

# Visualize results
annotator = ImageAnnotator()
annotator.save_annotated_images(results, image_arrays)

# Get and save statistics
stats = pipeline.get_statistics()
pipeline.save_statistics(stats)
```

### Processing Single Image

```python
from detection_pipeline import DetectionPipeline
from pathlib import Path

pipeline = DetectionPipeline()

# Process single image
result = pipeline.process_image(Path("images/test.jpg"))
if result:
    output, image = result
    print(f"People detected: {len(output['detections']['people'])}")
    print(f"Banners detected: {len(output['detections']['banners'])}")
```

### Custom Configuration

```python
from config import YOLO_CONFIDENCE_THRESHOLD, YOLO_MODEL
from detection_pipeline import DetectionPipeline

# Create pipeline with custom settings
pipeline = DetectionPipeline(yolo_model="yolov5l")  # Larger model

# Adjust confidence threshold
pipeline.yolo_model.conf = 0.7  # Higher confidence
```

---

## Output Format

### Detection Output (detections.json)

```json
[
  {
    "image_id": "street_001.jpg",
    "image_size": {"width": 1280, "height": 720},
    "detections": {
      "people": [
        {
          "x_min": 34,
          "y_min": 50,
          "x_max": 120,
          "y_max": 310,
          "confidence": 0.95
        }
      ],
      "banners": [
        {
          "x_min": 50,
          "y_min": 400,
          "x_max": 400,
          "y_max": 480,
          "confidence": 0.92,
          "text": "Welcome to the park"
        }
      ]
    }
  }
]
```

### Statistics Output (statistics.json)

```json
{
  "summary": {
    "total_images_scanned": 5,
    "total_images_processed": 5,
    "corrupt_images_count": 0,
    "total_people_detected": 15,
    "total_banners_detected": 8
  },
  "averages": {
    "people_per_image": 3.0,
    "banners_per_image": 1.6,
    "people_confidence": 0.92,
    "banners_confidence": 0.89
  },
  "extremes": {
    "max_people_in_image": 5,
    "min_people_in_image": 2,
    "max_banners_in_image": 3,
    "min_banners_in_image": 0
  },
  "corrupt_images": []
}
```

---

## Testing

### Run All Tests

```bash
# Windows
run_test.bat

# Linux/MacOS
./run_test.sh
```

### Run Specific Tests

```bash
# Run only unit tests
pytest tests/ -m unit -v

# Run only integration tests
pytest tests/ -m integration -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

### Test Categories

- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end pipeline testing
- **Performance Tests**: Throughput and latency validation
- **Persistence Tests**: Data integrity and recovery

### Test Report

After running tests, view the HTML report:
```bash
output/test_reports/report.html
```

---

## Docker Deployment

### Build Docker Image

```bash
docker build -t detection-pipeline:latest .
```

### Run with Docker

```bash
# Single run
docker run --rm -v $(pwd)/images:/app/images -v $(pwd)/output:/app/output detection-pipeline:latest

# Using Docker Compose
docker-compose up
```

### GPU Support

To enable GPU acceleration:

1. Install NVIDIA Docker runtime
2. Modify `docker-compose.yml`:
```yaml
services:
  detection-pipeline:
    runtime: nvidia
    environment:
      - DEVICE=cuda
```

3. Build and run:
```bash
docker-compose up
```

---

## Performance Tuning

### GPU Acceleration

To use GPU (if available):

1. Install PyTorch with CUDA support:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

2. Update config.py:
```python
DEVICE = "cuda"  # Instead of "cpu"
```

### Batch Processing

For large image sets:

```python
from config import BATCH_SIZE
from detection_pipeline import DetectionPipeline

# Adjust batch size (default: 1)
pipeline.yolo_model.batch_size = 4  # Process 4 images at once
```

### Model Selection

- **nano/small**: Fast, lower accuracy (~50 FPS)
- **medium**: Balanced (~30 FPS)
- **large/xlarge**: Slow, higher accuracy (~10 FPS)

---

## Troubleshooting

### Common Issues

#### Issue: YOLO model download fails
**Solution**:
```bash
# Manually download model
python -c "import yolov5; yolov5.load('yolov5s')"
```

#### Issue: Out of memory errors
**Solutions**:
1. Reduce image size in config.py
2. Use smaller YOLO model (nano instead of xlarge)
3. Enable GPU: set `DEVICE="cuda"`
4. Process images in smaller batches

#### Issue: OCR is very slow
**Solutions**:
1. Increase `TEXT_CONFIDENCE_THRESHOLD` to filter weak detections
2. Use GPU for OCR: `easyocr.Reader(..., gpu=True)`
3. Crop text regions instead of full image

#### Issue: Corrupted image warnings
**Solution**:
```python
# Log and skip corrupted images automatically
# Check output/json_results/statistics.json for list
```

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## API Reference

### DetectionPipeline

```python
class DetectionPipeline:
    def __init__(self, yolo_model="yolov5s", ocr_language="en")
    def load_image(image_path: Path) -> Tuple[np.ndarray, Tuple[int, int]]
    def detect_people(image: np.ndarray) -> List[Dict]
    def detect_text(image: np.ndarray) -> List[Dict]
    def process_image(image_path: Path) -> Optional[Dict]
    def process_all_images() -> Tuple[List[Dict], Dict]
    def get_statistics() -> Dict
    def save_results(results: List[Dict]) -> None
    def save_statistics(statistics: Dict) -> None
```

### ImageAnnotator

```python
class ImageAnnotator:
    def __init__(self)
    def draw_bbox(image, x_min, y_min, x_max, y_max, color, label, confidence)
    def annotate_image(image, people_detections, banner_detections) -> np.ndarray
    def save_annotated_images(results, image_arrays) -> None
```

---

## Support & Contributing

For issues, questions, or contributions:
1. Check troubleshooting section
2. Review test cases for usage examples
3. Check logs in output/test_reports/

---

**Last Updated**: 2024
**Version**: 1.0
