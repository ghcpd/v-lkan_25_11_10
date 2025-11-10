"""Main entry point that runs the complete detection and visualization pipeline."""
import logging
from detection_pipeline import DetectionPipeline
from visualizer import ImageAnnotator
from config import OUTPUT_IMAGES_DIR

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def run_complete_pipeline():
    """Run the complete detection and visualization pipeline."""
    logger.info("\n" + "=" * 80)
    logger.info("STARTING COMPLETE DETECTION AND VISUALIZATION PIPELINE")
    logger.info("=" * 80)
    
    # Step 1: Run detection pipeline
    logger.info("\n[STEP 1] Running detection pipeline...")
    pipeline = DetectionPipeline()
    results, image_arrays, stats = pipeline.process_all_images()
    
    # Step 2: Visualize results
    logger.info("\n[STEP 2] Creating annotated images...")
    annotator = ImageAnnotator()
    annotator.save_annotated_images(results, image_arrays)
    
    logger.info("\n" + "=" * 80)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 80)
    logger.info(f"✓ Annotated images saved to: {OUTPUT_IMAGES_DIR}")
    logger.info(f"✓ Detection results saved to: output/json_results/detections.json")
    logger.info(f"✓ Statistics saved to: output/json_results/statistics.json")
    logger.info("=" * 80 + "\n")


if __name__ == "__main__":
    run_complete_pipeline()
