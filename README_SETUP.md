# Computer Vision Detection Pipeline

A production-ready Python solution for detecting people and textual content in images using state-of-the-art deep learning models.

## 🎯 Features

✅ **Person Detection** - YOLOv5 real-time object detection  
✅ **Text Detection & OCR** - Extract text from banners and signs  
✅ **Batch Processing** - Process multiple images efficiently  
✅ **Annotated Output** - Visualize detections with bounding boxes  
✅ **JSON Export** - Structured detection results and statistics  
✅ **Error Handling** - Gracefully handle corrupted/invalid images  
✅ **Configurable** - Adjust thresholds and models via config.py  
✅ **Docker Support** - Containerized deployment  
✅ **Comprehensive Tests** - Unit, integration, and performance tests  
✅ **Detailed Documentation** - Complete API and usage guides  

## 📋 Requirements

- **Python**: 3.8 or higher
- **Disk Space**: ~5GB (for model downloads)
- **RAM**: 4GB minimum (8GB+ recommended)
- **Optional**: NVIDIA GPU with CUDA support for faster inference

## 🚀 Quick Start

### 1. Setup (Windows)
```bash
# Clone or navigate to project
cd v-lkan_25_11_10

# Run setup
setup.bat

# Activate environment
venv\Scripts\activate.bat
```

### 2. Setup (Linux/MacOS)
```bash
cd v-lkan_25_11_10
chmod +x setup.sh
./setup.sh
source venv/bin/activate
```

### 3. Run Detection
```bash
# Process all images and generate results
python run_detection.py
```

### 4. View Results
- **Annotated Images**: `output/output_images/annotated_*.jpg`
- **Detections**: `output/json_results/detections.json`
- **Statistics**: `output/json_results/statistics.json`

## 📁 Project Structure

```
v-lkan_25_11_10/
├── README.md                    # This file
├── DOCUMENTATION.md             # Comprehensive documentation
├── config.py                    # Configuration settings
├── detection_pipeline.py        # Main detection logic
├── visualizer.py                # Image annotation
├── run_detection.py             # Main entry point
├── test_report_template.py      # Test reporting
├── requirements.txt             # Python dependencies
├── pytest.ini                   # Pytest configuration
├── .gitignore                   # Git ignore rules
│
├── setup.bat / setup.sh         # Environment setup scripts
├── run_test.bat / run_test.sh   # Test runner scripts
│
├── Dockerfile                   # Docker configuration
├── docker-compose.yml           # Docker Compose config
│
├── images/                      # Input images directory
│   ├── images_1.jpg
│   ├── images_2.png
│   └── ...
│
├── output/                      # Output directory (auto-created)
│   ├── output_images/           # Annotated images
│   ├── json_results/            # Detection & statistics JSON
│   └── test_reports/            # Test reports
│
└── tests/                       # Test suite
    ├── test_detection.py        # Unit & integration tests
    ├── conftest.py              # Pytest configuration
    └── __init__.py
```

## 🔧 Configuration

Edit `config.py` to customize detection:

```python
# Detection Models
YOLO_MODEL = "yolov5s"                 # Model size
YOLO_CONFIDENCE_THRESHOLD = 0.5        # Min confidence
OCR_LANGUAGE = "en"                    # OCR language
TEXT_CONFIDENCE_THRESHOLD = 0.3        # Min text confidence

# Performance
DEVICE = "cpu"                         # Use "cuda" for GPU
BATCH_SIZE = 1

# Visualization
BBOX_PERSON_COLOR = (0, 255, 0)       # Green
BBOX_BANNER_COLOR = (0, 0, 255)       # Red
```

## 📊 Output Format

### Detection Results (detections.json)
```json
{
  "image_id": "street_001.jpg",
  "detections": {
    "people": [
      {"x_min": 34, "y_min": 50, "x_max": 120, "y_max": 310, "confidence": 0.95}
    ],
    "banners": [
      {"x_min": 50, "y_min": 400, "x_max": 400, "y_max": 480, 
       "confidence": 0.92, "text": "Welcome to the park"}
    ]
  }
}
```

### Statistics (statistics.json)
```json
{
  "summary": {
    "total_images_scanned": 5,
    "total_people_detected": 15,
    "total_banners_detected": 8
  },
  "averages": {
    "people_per_image": 3.0,
    "banners_per_image": 1.6,
    "people_confidence": 0.92
  }
}
```

## 🧪 Testing

```bash
# Run all tests
run_test.bat                # Windows
./run_test.sh              # Linux/MacOS

# Run specific test category
pytest tests/ -m unit -v                    # Unit tests
pytest tests/ -m integration -v             # Integration tests
pytest tests/ --cov=. --cov-report=html    # With coverage

# View test report
output/test_reports/report.html
```

## 🐳 Docker Deployment

### Build Image
```bash
docker build -t detection-pipeline:latest .
```

### Run with Docker
```bash
docker run --rm -v $(pwd)/images:/app/images -v $(pwd)/output:/app/output detection-pipeline:latest
```

### Using Docker Compose
```bash
docker-compose up
```

## 🚄 Performance

### Model Performance
| Model | Speed | Accuracy | Memory |
|-------|-------|----------|--------|
| YOLOv5n (nano) | ~55 FPS | 83% | 2GB |
| YOLOv5s (small) | ~35 FPS | 85% | 3GB |
| YOLOv5m (medium) | ~20 FPS | 88% | 5GB |
| YOLOv5l (large) | ~10 FPS | 90% | 8GB |

### GPU Acceleration
With NVIDIA GPU and CUDA:
- ~5-10x faster inference
- Enables real-time processing (>30 FPS)

Enable GPU:
```python
# In config.py
DEVICE = "cuda"
```

## 🐛 Troubleshooting

### Issue: Out of Memory
**Solution**: Use smaller YOLO model or reduce MAX_IMAGE_SIZE in config.py

### Issue: Slow Processing
**Solution**: Enable GPU support or use batch processing

### Issue: OCR Misreads Text
**Solution**: Increase TEXT_CONFIDENCE_THRESHOLD to filter weak detections

### Issue: Models Not Downloading
**Solution**: Manually download with:
```bash
python -c "import yolov5; yolov5.load('yolov5s')"
```

For more troubleshooting, see [DOCUMENTATION.md](DOCUMENTATION.md)

## 📖 Full Documentation

See [DOCUMENTATION.md](DOCUMENTATION.md) for:
- Detailed API reference
- Advanced configuration
- Performance optimization
- Deployment guides
- Complete troubleshooting

## 🤝 Contributing

To improve this project:
1. Run tests: `run_test.bat` (Windows) or `./run_test.sh` (Linux/MacOS)
2. Check coverage: `pytest --cov=.`
3. Follow existing code style
4. Update tests for new features

## 📝 License

See LICENSE file for details.

## 🙏 Acknowledgments

- **YOLOv5**: https://github.com/ultralytics/yolov5
- **EasyOCR**: https://github.com/JaidedAI/EasyOCR
- **OpenCV**: https://opencv.org/

## 📞 Support

- Check [DOCUMENTATION.md](DOCUMENTATION.md)
- Review test cases in `tests/`
- Check logs in `output/test_reports/`

---

**Version**: 1.0  
**Last Updated**: November 2024  
**Status**: Production Ready
