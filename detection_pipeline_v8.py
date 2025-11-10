"""Main detection pipeline for people and text detection - Ultralytics YOLOv8 Version"""
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import cv2
import numpy as np
from PIL import Image
import easyocr

from config import (
    INPUT_IMAGE_DIR,
    OUTPUT_JSON_DIR,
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
    
    def __init__(self, yolo_model=None):
        """
        Initialize the detection pipeline.
        
        Args:
            yolo_model: Pre-loaded YOLOv8 model (optional). If None, loads yolov8n
        """
        logger.info(f"Initializing detection pipeline with YOLOv8 and {OCR_LANGUAGE} OCR")
        
        # Load or use provided YOLO model
        try:
            if yolo_model is not None:
                self.yolo_model = yolo_model
                logger.info(f"✓ Using pre-loaded YOLO model")
            else:
                from ultralytics import YOLO
                self.yolo_model = YOLO('yolov8n.pt')  # nano model for speed
                logger.info(f"✓ YOLOv8 model loaded")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
        
        # Initialize OCR reader
        try:
            self.ocr_reader = easyocr.Reader([OCR_LANGUAGE], gpu=(DEVICE == "cuda"))
            logger.info(f"✓ OCR reader initialized for {OCR_LANGUAGE}")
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
            image_path: Path to image file
            
        Returns:
            Tuple of (image array, original size) or None if invalid
        """
        try:
            # Check file exists and format
            if not image_path.exists():
                logger.warning(f"Image not found: {image_path}")
                return None
            
            if image_path.suffix.lower() not in SUPPORTED_IMAGE_FORMATS:
                logger.warning(f"Unsupported format: {image_path}")
                return None
            
            # Load image
            img = cv2.imread(str(image_path))
            if img is None:
                if LOG_CORRUPT_IMAGES:
                    logger.warning(f"Corrupt or unreadable image: {image_path}")
                    self.stats["corrupt_images"].append(str(image_path))
                return None
            
            original_size = img.shape[:2]
            
            # Resize if needed
            height, width = img.shape[:2]
            if width > MAX_IMAGE_SIZE[0] or height > MAX_IMAGE_SIZE[1]:
                scale = min(MAX_IMAGE_SIZE[0] / width, MAX_IMAGE_SIZE[1] / height)
                new_width, new_height = int(width * scale), int(height * scale)
                img = cv2.resize(img, (new_width, new_height))
                if VERBOSE:
                    logger.debug(f"Resized {image_path.name} to {new_width}x{new_height}")
            
            return img, original_size
        
        except Exception as e:
            logger.warning(f"Error loading image {image_path}: {e}")
            return None
    
    def detect_people(self, image: np.ndarray) -> List[Dict]:
        """
        Detect people in image using YOLOv8.
        
        Args:
            image: Image array (BGR from OpenCV)
            
        Returns:
            List of detections with format: 
            [{"bbox": [x1, y1, x2, y2], "confidence": float}, ...]
        """
        try:
            # Run inference (YOLOv8 expects RGB)
            results = self.yolo_model(image, conf=YOLO_CONFIDENCE_THRESHOLD, verbose=False)
            
            detections = []
            for result in results:
                if result.boxes is None:
                    continue
                    
                for box in result.boxes:
                    # Filter for person class (class_id = 0 in COCO)
                    if int(box.cls[0]) == YOLO_PERSON_CLASS_ID:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        conf = float(box.conf[0])
                        
                        detections.append({
                            "bbox": [x1, y1, x2, y2],
                            "confidence": conf,
                            "class": "person"
                        })
                        
                        self.stats["people_confidence"].append(conf)
            
            self.stats["total_people"] += len(detections)
            return detections
        
        except Exception as e:
            logger.error(f"Error in people detection: {e}")
            return []
    
    def detect_text(self, image: np.ndarray) -> List[Dict]:
        """
        Detect text/banners in image using EasyOCR.
        
        Args:
            image: Image array (BGR from OpenCV)
            
        Returns:
            List of text detections with format:
            [{"bbox": [[x1,y1], [x2,y2], [x3,y3], [x4,y4]], "text": str, "confidence": float}, ...]
        """
        try:
            # EasyOCR expects BGR
            results = self.ocr_reader.readtext(image, detail=1)
            
            detections = []
            for detection in results:
                bbox_coords, text, confidence = detection
                
                # Filter by confidence
                if confidence < TEXT_CONFIDENCE_THRESHOLD:
                    continue
                
                # Convert bbox format
                bbox = [[int(x), int(y)] for x, y in bbox_coords]
                
                detections.append({
                    "bbox": bbox,
                    "text": text,
                    "confidence": confidence,
                    "class": "text"
                })
                
                self.stats["banners_confidence"].append(confidence)
            
            self.stats["total_banners"] += len(detections)
            return detections
        
        except Exception as e:
            logger.error(f"Error in text detection: {e}")
            return []
    
    def process_image(self, image_path: Path) -> Optional[Dict]:
        """
        Process single image for detection.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Detection result dict or None if failed
        """
        # Load image
        result = self.load_image(image_path)
        if result is None:
            return None
        
        image, original_size = result
        
        # Detect people
        people = self.detect_people(image)
        
        # Detect text
        text = self.detect_text(image)
        
        # Store statistics
        self.stats["people_per_image"].append(len(people))
        self.stats["banners_per_image"].append(len(text))
        self.stats["processed_images"] += 1
        
        return {
            "image": str(image_path.name),
            "original_size": original_size,
            "people": people,
            "banners": text,
            "timestamp": str(Path(image_path).stat().st_mtime)
        }
    
    def process_all_images(self) -> Dict[str, Dict]:
        """
        Process all images in input directory.
        
        Returns:
            Dictionary mapping image names to detection results
        """
        if not INPUT_IMAGE_DIR.exists():
            logger.error(f"Input directory not found: {INPUT_IMAGE_DIR}")
            return {}
        
        # Get image files
        image_files = sorted(INPUT_IMAGE_DIR.glob("*.[jp][pn][g]*"))
        if not image_files:
            logger.warning(f"No images found in {INPUT_IMAGE_DIR}")
            return {}
        
        self.stats["total_images"] = len(image_files)
        logger.info(f"Processing {len(image_files)} images...")
        
        detections = {}
        for i, image_path in enumerate(image_files, 1):
            logger.info(f"  [{i}/{len(image_files)}] Processing {image_path.name}...")
            result = self.process_image(image_path)
            if result:
                detections[image_path.name] = result
        
        logger.info(f"✓ Processed {self.stats['processed_images']} images successfully")
        return detections
    
    def get_statistics(self) -> Dict:
        """
        Calculate statistics from detection results.
        
        Returns:
            Dictionary with aggregated statistics
        """
        stats = {
            "total_images": self.stats["total_images"],
            "processed_images": self.stats["processed_images"],
            "total_people_detected": self.stats["total_people"],
            "total_banners_detected": self.stats["total_banners"],
            "people_per_image_avg": (
                sum(self.stats["people_per_image"]) / len(self.stats["people_per_image"])
                if self.stats["people_per_image"] else 0
            ),
            "banners_per_image_avg": (
                sum(self.stats["banners_per_image"]) / len(self.stats["banners_per_image"])
                if self.stats["banners_per_image"] else 0
            ),
            "people_confidence_avg": (
                sum(self.stats["people_confidence"]) / len(self.stats["people_confidence"])
                if self.stats["people_confidence"] else 0
            ),
            "banners_confidence_avg": (
                sum(self.stats["banners_confidence"]) / len(self.stats["banners_confidence"])
                if self.stats["banners_confidence"] else 0
            ),
            "corrupt_images_count": len(self.stats["corrupt_images"]),
            "corrupt_images": self.stats["corrupt_images"],
        }
        return stats
    
    def save_results(self, detections: Optional[Dict] = None, filename: str = "detections.json") -> bool:
        """Save detection results to JSON file."""
        try:
            if detections is None:
                detections = self.process_all_images()
            
            output_file = OUTPUT_JSON_DIR / filename
            with open(output_file, 'w') as f:
                json.dump(detections, f, indent=2)
            
            logger.info(f"✓ Saved detections to {output_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
            return False
    
    def save_statistics(self, filename: str = "statistics.json") -> bool:
        """Save statistics to JSON file."""
        try:
            stats = self.get_statistics()
            output_file = OUTPUT_JSON_DIR / filename
            with open(output_file, 'w') as f:
                json.dump(stats, f, indent=2)
            
            logger.info(f"✓ Saved statistics to {output_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save statistics: {e}")
            return False
