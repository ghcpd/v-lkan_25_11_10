"""Visualization module for annotating images with detected objects - YOLOv8 Version"""
import json
import logging
from pathlib import Path
from typing import Dict, Tuple, List
import cv2
import numpy as np
from config import (
    INPUT_IMAGE_DIR,
    OUTPUT_IMAGES_DIR,
    BBOX_PERSON_COLOR,
    BBOX_BANNER_COLOR,
    BBOX_THICKNESS,
    TEXT_FONT_SCALE,
    TEXT_THICKNESS,
    TEXT_BACKGROUND_COLOR,
)

logger = logging.getLogger(__name__)


class ImageAnnotator:
    """Annotate images with bounding boxes and detected text."""
    
    def __init__(self):
        """Initialize the annotator."""
        self.font = cv2.FONT_HERSHEY_SIMPLEX
    
    def draw_bbox(
        self,
        image: np.ndarray,
        x_min: int,
        y_min: int,
        x_max: int,
        y_max: int,
        color: Tuple[int, int, int],
        label: str = "",
        confidence: float = None,
    ) -> None:
        """
        Draw a bounding box on the image.
        
        Args:
            image: Image array to draw on
            x_min, y_min: Top-left coordinates
            x_max, y_max: Bottom-right coordinates
            color: Box color (B, G, R)
            label: Label text to display
            confidence: Confidence score to display
        """
        # Draw rectangle
        cv2.rectangle(image, (x_min, y_min), (x_max, y_max), color, BBOX_THICKNESS)
        
        # Draw label with confidence if provided
        if label or confidence is not None:
            text = label
            if confidence is not None:
                text += f" ({confidence:.2f})"
            
            text_size = cv2.getTextSize(text, self.font, TEXT_FONT_SCALE, TEXT_THICKNESS)[0]
            
            # Background for text
            text_x = x_min
            text_y = y_min - 5
            cv2.rectangle(
                image,
                (text_x, text_y - text_size[1] - 5),
                (text_x + text_size[0] + 5, text_y + 5),
                color,
                -1,
            )
            
            # Text
            text_color = (0, 0, 0) if sum(color) > 382 else (255, 255, 255)
            cv2.putText(
                image,
                text,
                (text_x + 2, text_y - 2),
                self.font,
                TEXT_FONT_SCALE,
                text_color,
                TEXT_THICKNESS,
            )
    
    def annotate_image(
        self,
        image: np.ndarray,
        people_detections: List[Dict],
        banner_detections: List[Dict],
    ) -> np.ndarray:
        """
        Annotate image with people and banner detections.
        
        Args:
            image: Input image array
            people_detections: List of person detection dictionaries
            banner_detections: List of banner detection dictionaries
            
        Returns:
            Annotated image
        """
        annotated = image.copy()
        
        # Draw people (green boxes)
        for detection in people_detections:
            x1, y1, x2, y2 = detection["bbox"]
            confidence = detection.get("confidence", 0)
            self.draw_bbox(annotated, x1, y1, x2, y2, BBOX_PERSON_COLOR, "Person", confidence)
        
        # Draw banners/text (red boxes with text)
        for detection in banner_detections:
            bbox = detection["bbox"]
            
            # Get bounding box from quad format or direct format
            if isinstance(bbox[0], (list, tuple)):
                # Quad format: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                x_coords = [p[0] for p in bbox]
                y_coords = [p[1] for p in bbox]
                x1, y1 = min(x_coords), min(y_coords)
                x2, y2 = max(x_coords), max(y_coords)
            else:
                # Direct format: [x1, y1, x2, y2]
                x1, y1, x2, y2 = bbox
            
            confidence = detection.get("confidence", 0)
            text = detection.get("text", "Text")[:30]  # Limit text length
            
            # Draw rectangle
            cv2.rectangle(annotated, (x1, y1), (x2, y2), BBOX_BANNER_COLOR, BBOX_THICKNESS)
            
            # Draw text label
            label_text = f"{text} ({confidence:.2f})"
            text_size = cv2.getTextSize(label_text, self.font, TEXT_FONT_SCALE * 0.7, TEXT_THICKNESS)[0]
            
            # Text background
            text_x = x1
            text_y = max(y1 - 5, text_size[1] + 5)
            
            overlay = annotated.copy()
            cv2.rectangle(
                overlay,
                (text_x - 5, text_y - text_size[1] - 5),
                (text_x + text_size[0] + 5, text_y + 5),
                TEXT_BACKGROUND_COLOR,
                -1,
            )
            cv2.addWeighted(overlay, 0.7, annotated, 0.3, 0, annotated)
            
            # Text
            cv2.putText(
                annotated,
                label_text,
                (text_x, text_y),
                self.font,
                TEXT_FONT_SCALE * 0.7,
                (0, 0, 0),
                TEXT_THICKNESS,
            )
        
        return annotated
    
    def save_annotated_images(self, detections: Dict[str, Dict]) -> None:
        """
        Save annotated images from detection results.
        
        Args:
            detections: Dictionary mapping image names to detection results
        """
        logger.info(f"Saving annotated images to: {OUTPUT_IMAGES_DIR}")
        
        for image_name, detection_result in detections.items():
            # Load original image
            image_path = INPUT_IMAGE_DIR / image_name
            if not image_path.exists():
                logger.warning(f"Image not found: {image_path}")
                continue
            
            image = cv2.imread(str(image_path))
            if image is None:
                logger.warning(f"Failed to load image: {image_path}")
                continue
            
            # Annotate
            people = detection_result.get("people", [])
            banners = detection_result.get("banners", [])
            
            annotated = self.annotate_image(image, people, banners)
            
            # Save
            output_path = OUTPUT_IMAGES_DIR / f"annotated_{image_name}"
            cv2.imwrite(str(output_path), annotated)
            logger.info(f"✓ Saved: {output_path.name}")


def main():
    """Annotate all detected images."""
    # Load results
    with open("output/json_results/detections.json") as f:
        detections = json.load(f)
    
    annotator = ImageAnnotator()
    annotator.save_annotated_images(detections)
    logger.info("Annotation complete!")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
