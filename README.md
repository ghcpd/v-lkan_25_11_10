# v-lkan_25_11_10

This repository includes a lightweight detection pipeline to find people and banner text in an image folder and produce annotated images and JSON outputs.

Usage

- Install dependencies: pip install -r requirements.txt
- Run detection: python run.py --input images --output output
- Annotated images are saved to `output/output_images`; detections saved to `output/detection_results.json` and summary in `output/summary.json`.

There are run scripts for convenience:
- `run_test.sh` (bash)
- `run_test.cmd` (Windows cmd)

Docker

- Build: docker build -t detection:latest .
- Run: docker run --rm -v $(pwd)/images:/app/images detection:latest

Notes

- Person detection uses YOLOv8 (`ultralytics` library). The first run downloads weights automatically.
- Text detection uses EasyOCR. Be aware that EasyOCR downloads model files the first time and works offline afterwards.
- For OCR accuracy, adding `tesseract-ocr` packages or using system-installed languages may improve results.

Testing

- Run `pytest` to run the provided unit tests, which check OCR on a synthetic banner image and that a blank image returns zero people.

Output JSON format

One JSON array with per-image detection results is saved to `output/detection_results.json`.

Example item:

{
	"image_id": "street_001.jpg",
	"detections": {
		"people": [
			{"x_min": 34, "y_min": 50, "x_max": 120, "y_max": 310, "confidence": 0.95}
		],
		"banners": [
			{"x_min": 50, "y_min": 400, "x_max": 400, "y_max": 480, "confidence": 0.92, "text": "Welcome"}
		]
	}
}

If an image cannot be read, an object like this is produced:

{"image_id": "missing.jpg", "detections": {"people": [], "banners": []}, "error": "corrupt_or_unreadable"}