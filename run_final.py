#!/usr/bin/env python3
"""
Complete Detection and Visualization Pipeline
Using YOLOv8 + EasyOCR
"""

import logging
import sys
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_complete_pipeline():
    """Run the complete detection and visualization pipeline"""
    
    logger.info("=" * 80)
    logger.info("DETECTION PIPELINE - YOLOv8 + EasyOCR")
    logger.info("=" * 80)
    logger.info("")

    try:
        from detection_pipeline_v8 import DetectionPipeline
        from visualizer_v8 import ImageAnnotator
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
    
    logger.info(f"Found {len(image_files)} images")
    logger.info("")

    try:
        # Step 1: Run detection pipeline
        logger.info("[STEP 1] Initializing detection pipeline...")
        pipeline = DetectionPipeline()
        
        logger.info("[STEP 2] Running detections...")
        detections = pipeline.process_all_images()
        logger.info(f"✓ Processed {len(detections)} images")
        
        # Save detection results
        pipeline.save_results(detections)
        logger.info("")

        # Step 2: Calculate statistics
        logger.info("[STEP 3] Calculating statistics...")
        statistics = pipeline.get_statistics()
        pipeline.save_statistics()
        logger.info("")

        # Step 3: Visualize results
        logger.info("[STEP 4] Creating annotated images...")
        annotator = ImageAnnotator()
        annotator.save_annotated_images(detections)
        logger.info("")

        # Step 4: Print summary
        logger.info("=" * 80)
        logger.info("PIPELINE COMPLETE - RESULTS SUMMARY")
        logger.info("=" * 80)
        logger.info(f"Total images processed: {statistics.get('total_images', 0)}")
        logger.info(f"Successfully processed: {statistics.get('processed_images', 0)}")
        logger.info(f"Corrupt/skipped: {statistics.get('corrupt_images_count', 0)}")
        logger.info("")
        logger.info(f"People detected: {statistics.get('total_people_detected', 0)}")
        logger.info(f"  - Average per image: {statistics.get('people_per_image_avg', 0):.2f}")
        logger.info(f"  - Average confidence: {statistics.get('people_confidence_avg', 0):.3f}")
        logger.info("")
        logger.info(f"Banners/Text detected: {statistics.get('total_banners_detected', 0)}")
        logger.info(f"  - Average per image: {statistics.get('banners_per_image_avg', 0):.2f}")
        logger.info(f"  - Average confidence: {statistics.get('banners_confidence_avg', 0):.3f}")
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
