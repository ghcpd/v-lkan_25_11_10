"""Main detection pipeline for people and text detection."""
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import cv2
import numpy as np
from PIL import Image
import easyocr
import yolov5
from config import (
    INPUT_IMAGE_DIR,
    OUTPUT_JSON_DIR,
    YOLO_MODEL,
    YOLO_CONFIDENCE_THRESHOLD,
    YOLO_PERSON_CLASS_ID,
    OCR_LANGUAGE,
    TEXT_CONFIDENCE_THRESHOLD,
    SUPPORTED_IMAGE_FORMATS,
    MAX_IMAGE_SIZE,
    MIN_IMAGE_SIZE,
    DEVICE,
    VERBOSE,
    LOG_CORRUPT_IMAGES,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class DetectionPipeline:
    """Unified pipeline for detecting people and text in images."""
    
    def __init__(self, yolo_model_instance=None, yolo_model: str = YOLO_MODEL, ocr_language: str = OCR_LANGUAGE):
        """
        Initialize the detection pipeline.
        
        Args:
            yolo_model_instance: Pre-loaded YOLO model (optional)
            yolo_model: YOLOv5 model size (nano, small, medium, large, xlarge)
            ocr_language: Language for OCR
        """
        logger.info(f"Initializing detection pipeline with {yolo_model} and {ocr_language} OCR")
        
        # Load YOLO model
        try:
            if yolo_model_instance is not None:
                self.yolo_model = yolo_model_instance
                logger.info(f"✓ Using pre-loaded YOLO model")
            else:
                self.yolo_model = yolov5.load(yolo_model, device=DEVICE)
                logger.info(f"✓ YOLO model loaded: {yolo_model}")
            
            self.yolo_model.conf = YOLO_CONFIDENCE_THRESHOLD
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
        
        # Initialize OCR reader
        try:
            self.ocr_reader = easyocr.Reader([ocr_language], gpu=(DEVICE == "cuda"))
            logger.info(f"✓ OCR reader initialized for {ocr_language}")
        except Exception as e:
            logger.error(f"Failed to initialize OCR: {e}")
            raise
        
        self.stats = {
            "total_images": 0,
            "processed_images": 0,
            "corrupt_images": [],
            "total_people": 0,
            "total_banners": 0,
            "people_confidence": [],
            "banners_confidence": [],
            "people_per_image": [],
            "banners_per_image": [],
        }
    
    def load_image(self, image_path: Path) -> Optional[Tuple[np.ndarray, Tuple[int, int]]]:
        """
        Load and validate an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tuple of (image array, original size) or None if image is corrupt/invalid
        """
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                logger.warning(f"Failed to load image: {image_path}")
                if LOG_CORRUPT_IMAGES:
                    self.stats["corrupt_images"].append(str(image_path))
                return None
            
            height, width = img.shape[:2]
            original_size = (width, height)
            
            # Check image size constraints
            if width < MIN_IMAGE_SIZE[0] or height < MIN_IMAGE_SIZE[1]:
                logger.warning(f"Image too small: {image_path} ({width}x{height})")
                return None
            
            # Resize if too large
            if width > MAX_IMAGE_SIZE[0] or height > MAX_IMAGE_SIZE[1]:
                scale = min(MAX_IMAGE_SIZE[0] / width, MAX_IMAGE_SIZE[1] / height)
                new_width, new_height = int(width * scale), int(height * scale)
                img = cv2.resize(img, (new_width, new_height))
                logger.info(f"Resized image from {width}x{height} to {new_width}x{new_height}")
            
            return img, original_size
        
        except Exception as e:
            logger.error(f"Error loading image {image_path}: {e}")
            if LOG_CORRUPT_IMAGES:
                self.stats["corrupt_images"].append(str(image_path))
            return None
    
    def detect_people(self, image: np.ndarray) -> List[Dict]:
        """
        Detect people in the image using YOLOv5.
        
        Args:
            image: Input image array (BGR format)
            
        Returns:
            List of detection dictionaries with bounding boxes and confidence
        """
        try:
            results = self.yolo_model(image)
            detections = []
            
            for *box, conf, cls in results.xyxy[0].cpu().numpy():
                # Filter for person class only
                if int(cls) == YOLO_PERSON_CLASS_ID:
                    x_min, y_min, x_max, y_max = map(int, box)
                    confidence = float(conf)
                    
                    detections.append({
                        "x_min": x_min,
                        "y_min": y_min,
                        "x_max": x_max,
                        "y_max": y_max,
                        "confidence": round(confidence, 4),
                    })
            
            return detections
        
        except Exception as e:
            logger.error(f"Error in person detection: {e}")
            return []
    
    def detect_text(self, image: np.ndarray) -> List[Dict]:
        """
        Detect and extract text from banners/signs using EasyOCR.
        
        Args:
            image: Input image array (BGR format)
            
        Returns:
            List of detection dictionaries with bounding boxes, confidence, and text
        """
        try:
            # Convert BGR to RGB for OCR
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Run OCR
            results = self.ocr_reader.readtext(image_rgb, detail=1)
            detections = []
            
            for detection in results:
                # Each detection contains: (bounding_box, text, confidence)
                bbox, text, confidence = detection
                
                if confidence < TEXT_CONFIDENCE_THRESHOLD:
                    continue
                
                # Extract bounding box coordinates
                bbox = np.array(bbox, dtype=np.int32)
                x_min = int(np.min(bbox[:, 0]))
                y_min = int(np.min(bbox[:, 1]))
                x_max = int(np.max(bbox[:, 0]))
                y_max = int(np.max(bbox[:, 1]))
                
                detections.append({
                    "x_min": x_min,
                    "y_min": y_min,
                    "x_max": x_max,
                    "y_max": y_max,
                    "confidence": round(float(confidence), 4),
                    "text": text.strip(),
                })
            
            return detections
        
        except Exception as e:
            logger.error(f"Error in text detection: {e}")
            return []
    
    def process_image(self, image_path: Path) -> Optional[Dict]:
        """
        Process a single image for people and text detection.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Detection results dictionary or None if processing fails
        """
        logger.info(f"Processing: {image_path.name}")
        
        # Load image
        result = self.load_image(image_path)
        if result is None:
            return None
        
        image, original_size = result
        
        # Detect people
        people = self.detect_people(image)
        
        # Detect text
        banners = self.detect_text(image)
        
        # Prepare output
        output = {
            "image_id": image_path.name,
            "image_size": {"width": original_size[0], "height": original_size[1]},
            "detections": {
                "people": people,
                "banners": banners,
            },
        }
        
        # Update statistics
        self.stats["processed_images"] += 1
        self.stats["total_people"] += len(people)
        self.stats["total_banners"] += len(banners)
        self.stats["people_per_image"].append(len(people))
        self.stats["banners_per_image"].append(len(banners))
        
        for person in people:
            self.stats["people_confidence"].append(person["confidence"])
        for banner in banners:
            self.stats["banners_confidence"].append(banner["confidence"])
        
        return output, image
    
    def process_all_images(self) -> List[Dict]:
        """
        Process all images in the input directory.
        
        Returns:
            List of detection results for all processed images
        """
        logger.info(f"Scanning for images in: {INPUT_IMAGE_DIR}")
        
        # Find all image files
        image_files = []
        for fmt in SUPPORTED_IMAGE_FORMATS:
            image_files.extend(INPUT_IMAGE_DIR.glob(f"*{fmt}"))
            image_files.extend(INPUT_IMAGE_DIR.glob(f"*{fmt.upper()}"))
        
        image_files = sorted(set(image_files))
        self.stats["total_images"] = len(image_files)
        
        logger.info(f"Found {len(image_files)} images to process")
        
        all_results = []
        image_arrays = {}
        
        for image_path in image_files:
            result = self.process_image(image_path)
            if result is not None:
                output, image = result
                all_results.append(output)
                image_arrays[image_path.name] = image
        
        return all_results, image_arrays
    
    def get_statistics(self) -> Dict:
        """Compute and return statistics about detections."""
        stats_output = {
            "summary": {
                "total_images_scanned": self.stats["total_images"],
                "total_images_processed": self.stats["processed_images"],
                "corrupt_images_count": len(self.stats["corrupt_images"]),
                "total_people_detected": self.stats["total_people"],
                "total_banners_detected": self.stats["total_banners"],
            },
            "averages": {
                "people_per_image": (
                    round(self.stats["total_people"] / max(self.stats["processed_images"], 1), 2)
                ),
                "banners_per_image": (
                    round(self.stats["total_banners"] / max(self.stats["processed_images"], 1), 2)
                ),
                "people_confidence": (
                    round(np.mean(self.stats["people_confidence"]), 4)
                    if self.stats["people_confidence"] else 0.0
                ),
                "banners_confidence": (
                    round(np.mean(self.stats["banners_confidence"]), 4)
                    if self.stats["banners_confidence"] else 0.0
                ),
            },
            "extremes": {
                "max_people_in_image": (
                    max(self.stats["people_per_image"]) if self.stats["people_per_image"] else 0
                ),
                "min_people_in_image": (
                    min(self.stats["people_per_image"]) if self.stats["people_per_image"] else 0
                ),
                "max_banners_in_image": (
                    max(self.stats["banners_per_image"]) if self.stats["banners_per_image"] else 0
                ),
                "min_banners_in_image": (
                    min(self.stats["banners_per_image"]) if self.stats["banners_per_image"] else 0
                ),
            },
            "corrupt_images": self.stats["corrupt_images"],
        }
        
        return stats_output
    
    def save_results(self, results: List[Dict]) -> None:
        """Save detection results to JSON file."""
        output_file = OUTPUT_JSON_DIR / "detections.json"
        with open(output_file, "w") as f:
            json.dump(results, f, indent=2)
        logger.info(f"Detections saved to: {output_file}")
    
    def save_statistics(self, statistics: Dict) -> None:
        """Save statistics to JSON file."""
        output_file = OUTPUT_JSON_DIR / "statistics.json"
        with open(output_file, "w") as f:
            json.dump(statistics, f, indent=2)
        logger.info(f"Statistics saved to: {output_file}")
        
        # Also print statistics
        logger.info("\n" + "=" * 60)
        logger.info("DETECTION STATISTICS")
        logger.info("=" * 60)
        for key, value in statistics["summary"].items():
            logger.info(f"{key}: {value}")
        logger.info("\nAVERAGES:")
        for key, value in statistics["averages"].items():
            logger.info(f"  {key}: {value}")
        logger.info("\nEXTREMES:")
        for key, value in statistics["extremes"].items():
            logger.info(f"  {key}: {value}")
        logger.info("=" * 60 + "\n")


def main():
    """Main entry point."""
    # Initialize pipeline
    pipeline = DetectionPipeline()
    
    # Process all images
    results, image_arrays = pipeline.process_all_images()
    
    # Save results
    pipeline.save_results(results)
    
    # Compute and save statistics
    stats = pipeline.get_statistics()
    pipeline.save_statistics(stats)
    
    logger.info("Detection pipeline completed successfully!")
    return results, image_arrays, stats


if __name__ == "__main__":
    main()
