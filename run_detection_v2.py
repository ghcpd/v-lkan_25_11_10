#!/usr/bin/env python3
"""
Complete Detection and Visualization Pipeline
Detects people and text in images using YOLOv5 and EasyOCR
"""

import logging
import sys
from pathlib import Path
import torch

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_yolo_model():
    """Download and setup YOLOv5 model"""
    logger.info("Setting up YOLOv5 model...")
    try:
        # Use torch hub to load YOLOv5
        model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True, force_reload=False)
        model.to('cpu')
        logger.info("✓ YOLOv5 model loaded successfully")
        return model
    except Exception as e:
        logger.error(f"Failed to load YOLOv5: {e}")
        raise

def run_complete_pipeline():
    """Run the complete detection and visualization pipeline"""
    
    logger.info("=" * 80)
    logger.info("STARTING COMPLETE DETECTION AND VISUALIZATION PIPELINE")
    logger.info("=" * 80)
    logger.info("")

    # Import modules after env is ready
    try:
        from detection_pipeline import DetectionPipeline
        from visualizer import ImageAnnotator
        from config import OUTPUT_JSON_DIR, OUTPUT_IMAGES_DIR, INPUT_IMAGE_DIR
    except ImportError as e:
        logger.error(f"Failed to import modules: {e}")
        return False

    # Check if images exist
    if not INPUT_IMAGE_DIR.exists():
        logger.error(f"Input directory not found: {INPUT_IMAGE_DIR}")
        return False
    
    image_files = list(INPUT_IMAGE_DIR.glob("*.[jp][pn][g]*"))
    if not image_files:
        logger.warning(f"No images found in {INPUT_IMAGE_DIR}")
        logger.info("Please add images to the images/ folder")
        return False
    
    logger.info(f"Found {len(image_files)} images in {INPUT_IMAGE_DIR}")
    logger.info("")

    try:
        # Setup YOLO model first
        logger.info("[STEP 1] Setting up YOLO model...")
        yolo_model = setup_yolo_model()
        logger.info("")

        # Step 1: Run detection pipeline
        logger.info("[STEP 2] Running detection pipeline...")
        pipeline = DetectionPipeline(yolo_model_instance=yolo_model)
        detections = pipeline.process_all_images()
        logger.info(f"✓ Processed {len(detections)} images")
        
        # Save detection results
        pipeline.save_results()
        logger.info(f"✓ Saved detections to {OUTPUT_JSON_DIR / 'detections.json'}")
        logger.info("")

        # Step 2: Calculate statistics
        logger.info("[STEP 3] Calculating statistics...")
        statistics = pipeline.get_statistics()
        pipeline.save_statistics()
        logger.info(f"✓ Saved statistics to {OUTPUT_JSON_DIR / 'statistics.json'}")
        logger.info("")

        # Step 3: Visualize results
        logger.info("[STEP 4] Creating annotated images...")
        annotator = ImageAnnotator()
        annotator.save_annotated_images(detections)
        logger.info(f"✓ Saved annotated images to {OUTPUT_IMAGES_DIR}")
        logger.info("")

        # Step 4: Print summary
        logger.info("=" * 80)
        logger.info("PIPELINE COMPLETE - RESULTS SUMMARY")
        logger.info("=" * 80)
        logger.info(f"Total images processed: {statistics.get('total_images', 0)}")
        logger.info(f"Total people detected: {statistics.get('total_people_detected', 0)}")
        logger.info(f"Total text boxes detected: {statistics.get('total_text_boxes', 0)}")
        logger.info("")
        logger.info(f"📁 Output files:")
        logger.info(f"   - Detections: {OUTPUT_JSON_DIR / 'detections.json'}")
        logger.info(f"   - Statistics: {OUTPUT_JSON_DIR / 'statistics.json'}")
        logger.info(f"   - Images: {OUTPUT_IMAGES_DIR}/")
        logger.info("")
        
        return True

    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = run_complete_pipeline()
    sys.exit(0 if success else 1)
