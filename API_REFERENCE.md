# API Reference

Quick reference for the detection pipeline API.

## DetectionPipeline

Main class for running detections.

### Initialization

```python
from detection_pipeline import DetectionPipeline

pipeline = DetectionPipeline(
    yolo_model="yolov5s",    # Model size: nano, small, medium, large, xlarge
    ocr_language="en"         # Language for OCR
)
```

### Methods

#### load_image(image_path)
Load and validate a single image.

```python
result = pipeline.load_image(Path("image.jpg"))
if result:
    image, original_size = result
    print(f"Image size: {original_size}")
```

**Returns**: `(image_array, (width, height))` or `None`

#### detect_people(image)
Detect people in image using YOLO.

```python
people = pipeline.detect_people(image)
for person in people:
    print(f"Person at ({person['x_min']}, {person['y_min']})")
    print(f"Confidence: {person['confidence']}")
```

**Returns**: List of detection dicts with keys:
- `x_min, y_min, x_max, y_max` (coordinates)
- `confidence` (0.0-1.0)

#### detect_text(image)
Detect and extract text using OCR.

```python
banners = pipeline.detect_text(image)
for banner in banners:
    print(f"Text: '{banner['text']}'")
    print(f"Confidence: {banner['confidence']}")
```

**Returns**: List of detection dicts with keys:
- `x_min, y_min, x_max, y_max` (coordinates)
- `confidence` (0.0-1.0)
- `text` (extracted text)

#### process_image(image_path)
Process a single image (detect people + text).

```python
result = pipeline.process_image(Path("image.jpg"))
if result:
    output, image = result
    print(output)  # Detection results
    # output['detections']['people']
    # output['detections']['banners']
```

**Returns**: `(result_dict, image_array)` or `None`

#### process_all_images()
Process all images in input directory.

```python
results, image_arrays, stats = pipeline.process_all_images()
for result in results:
    print(f"{result['image_id']}: {len(result['detections']['people'])} people")
```

**Returns**: `(results_list, image_dict, statistics_dict)`

#### get_statistics()
Compute detection statistics.

```python
stats = pipeline.get_statistics()
print(f"Total people: {stats['summary']['total_people_detected']}")
print(f"Average per image: {stats['averages']['people_per_image']}")
```

**Returns**: Statistics dict

#### save_results(results)
Save detection results to JSON.

```python
pipeline.save_results(results)
# Saves to: output/json_results/detections.json
```

#### save_statistics(statistics)
Save statistics to JSON.

```python
pipeline.save_statistics(stats)
# Saves to: output/json_results/statistics.json
```

## ImageAnnotator

Class for visualizing detections.

### Initialization

```python
from visualizer import ImageAnnotator

annotator = ImageAnnotator()
```

### Methods

#### draw_bbox(image, x_min, y_min, x_max, y_max, color, label, confidence)
Draw a single bounding box.

```python
annotator.draw_bbox(
    image, 
    x_min=50, y_min=50, x_max=150, y_max=200,
    color=(0, 255, 0),  # Green
    label="Person",
    confidence=0.95
)
# Modifies image in-place
```

#### annotate_image(image, people_detections, banner_detections)
Annotate image with all detections.

```python
annotated = annotator.annotate_image(
    image,
    pipeline.detect_people(image),
    pipeline.detect_text(image)
)
cv2.imwrite("annotated.jpg", annotated)
```

**Returns**: Annotated image array

#### save_annotated_images(results, image_arrays)
Save all annotated images.

```python
annotator.save_annotated_images(results, image_arrays)
# Saves to: output/output_images/annotated_*.jpg
```

## Configuration

Edit `config.py` to customize:

```python
# Models
YOLO_MODEL = "yolov5s"
YOLO_CONFIDENCE_THRESHOLD = 0.5
OCR_LANGUAGE = "en"
TEXT_CONFIDENCE_THRESHOLD = 0.3

# Performance
DEVICE = "cpu"  # or "cuda"
BATCH_SIZE = 1
NUM_WORKERS = 0

# Image sizes
MAX_IMAGE_SIZE = (4096, 4096)
MIN_IMAGE_SIZE = (100, 100)

# Colors (BGR format)
BBOX_PERSON_COLOR = (0, 255, 0)
BBOX_BANNER_COLOR = (0, 0, 255)
```

## Common Workflows

### Basic Detection

```python
from detection_pipeline import DetectionPipeline
from visualizer import ImageAnnotator

# Initialize
pipeline = DetectionPipeline()
annotator = ImageAnnotator()

# Process
results, images, stats = pipeline.process_all_images()

# Visualize
annotator.save_annotated_images(results, images)

# Export
pipeline.save_results(results)
pipeline.save_statistics(stats)
```

### Single Image

```python
from pathlib import Path
from detection_pipeline import DetectionPipeline

pipeline = DetectionPipeline()
image_path = Path("test.jpg")

result = pipeline.process_image(image_path)
if result:
    output, image = result
    print(f"People: {len(output['detections']['people'])}")
    print(f"Banners: {len(output['detections']['banners'])}")
```

### High Accuracy Mode

```python
from detection_pipeline import DetectionPipeline

pipeline = DetectionPipeline(yolo_model="yolov5l")
pipeline.yolo_model.conf = 0.75  # Higher threshold
results, _, stats = pipeline.process_all_images()
```

### Fast Processing

```python
from detection_pipeline import DetectionPipeline
from config import YOLO_MODEL

pipeline = DetectionPipeline(yolo_model="yolov5n")  # Nano model
results, _, stats = pipeline.process_all_images()
```

## Error Handling

```python
from detection_pipeline import DetectionPipeline
import logging

logging.basicConfig(level=logging.DEBUG)

pipeline = DetectionPipeline()

try:
    results, _, stats = pipeline.process_all_images()
except Exception as e:
    print(f"Error: {e}")
    # Check logs for details
```

## Output Structures

### Detection Result

```python
{
    "image_id": "photo.jpg",
    "image_size": {"width": 1280, "height": 720},
    "detections": {
        "people": [
            {
                "x_min": 100,
                "y_min": 50,
                "x_max": 200,
                "y_max": 400,
                "confidence": 0.95
            }
        ],
        "banners": [
            {
                "x_min": 10,
                "y_min": 600,
                "x_max": 400,
                "y_max": 680,
                "confidence": 0.92,
                "text": "Welcome!"
            }
        ]
    }
}
```

### Statistics Result

```python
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

For more details, see [DOCUMENTATION.md](DOCUMENTATION.md)
