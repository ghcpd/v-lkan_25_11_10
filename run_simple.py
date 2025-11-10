#!/usr/bin/env python3
"""
Simple Detection Pipeline using Ultralytics YOLOv8
"""

import logging
import sys
import os
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_detection():
    """Run detection pipeline with fallback options"""
    
    logger.info("=" * 80)
    logger.info("DETECTION PIPELINE - SIMPLE VERSION")
    logger.info("=" * 80)
    logger.info("")

    from config import INPUT_IMAGE_DIR, OUTPUT_JSON_DIR, OUTPUT_IMAGES_DIR
    import json

    # Check images
    image_files = list(INPUT_IMAGE_DIR.glob("*.[jp][pn][g]*"))
    if not image_files:
        logger.error(f"No images found in {INPUT_IMAGE_DIR}")
        return False
    
    logger.info(f"Found {len(image_files)} images")
    
    try:
        # Try ultralytics first
        logger.info("Loading YOLO model from ultralytics...")
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')  # nano model
        logger.info("✓ YOLOv8 model loaded")
        
    except Exception as e:
        logger.warning(f"Ultralytics failed: {e}")
        try:
            logger.info("Trying alternative: torchvision...")
            import torch
            import torchvision
            # Use a pre-built detector
            logger.info("Using Faster R-CNN for detection...")
            
        except Exception as e2:
            logger.error(f"All models failed: {e2}")
            return False

    # Process images
    logger.info("")
    logger.info("[PROCESSING] Running detections...")
    
    detections = {}
    stats = {
        "total_images": len(image_files),
        "total_people": 0,
        "total_text": 0,
        "images": []
    }
    
    try:
        from detection_pipeline import DetectionPipeline
        from visualizer import ImageAnnotator
        import easyocr
        
        # Simple pipeline without pre-loaded model
        logger.info("Initializing detection pipeline...")
        pipeline = DetectionPipeline()
        
        logger.info("Processing images...")
        detections = pipeline.process_all_images()
        
        logger.info("Calculating statistics...")
        stats = pipeline.get_statistics()
        
        logger.info("Saving results...")
        pipeline.save_results()
        pipeline.save_statistics()
        
        logger.info("Creating annotated images...")
        annotator = ImageAnnotator()
        annotator.save_annotated_images(detections)
        
        logger.info("")
        logger.info("=" * 80)
        logger.info("RESULTS SUMMARY")
        logger.info("=" * 80)
        logger.info(f"Total images: {len(detections)}")
        logger.info(f"Total people detected: {stats.get('total_people_detected', 0)}")
        logger.info(f"Total banners detected: {stats.get('total_banners_detected', 0)}")
        logger.info("")
        logger.info(f"📁 Output files:")
        logger.info(f"   - Detections: {OUTPUT_JSON_DIR / 'detections.json'}")
        logger.info(f"   - Statistics: {OUTPUT_JSON_DIR / 'statistics.json'}")
        logger.info(f"   - Images: {OUTPUT_IMAGES_DIR}/")
        logger.info("")
        
        return True
        
    except Exception as e:
        logger.error(f"Detection failed: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = run_detection()
    sys.exit(0 if success else 1)
