"""Visualization module for annotating images with detected objects."""
import json
import logging
from pathlib import Path
from typing import Dict, Tuple, List
import cv2
import numpy as np
from config import (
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
            self.draw_bbox(
                annotated,
                detection["x_min"],
                detection["y_min"],
                detection["x_max"],
                detection["y_max"],
                BBOX_PERSON_COLOR,
                label="Person",
                confidence=detection["confidence"],
            )
        
        # Draw banners (red boxes with text)
        for detection in banner_detections:
            self.draw_bbox(
                annotated,
                detection["x_min"],
                detection["y_min"],
                detection["x_max"],
                detection["y_max"],
                BBOX_BANNER_COLOR,
                label="Banner",
                confidence=detection["confidence"],
            )
            
            # Add OCR text overlay inside the bounding box
            if detection.get("text"):
                text = detection["text"]
                x_center = (detection["x_min"] + detection["x_max"]) // 2
                y_center = (detection["y_min"] + detection["y_max"]) // 2
                
                text_size = cv2.getTextSize(text, self.font, TEXT_FONT_SCALE * 0.8, TEXT_THICKNESS)[0]
                text_x = x_center - text_size[0] // 2
                text_y = y_center + text_size[1] // 2
                
                # Semi-transparent background
                overlay = annotated.copy()
                cv2.rectangle(
                    overlay,
                    (text_x - 5, text_y - text_size[1] - 5),
                    (text_x + text_size[0] + 5, text_y + 5),
                    TEXT_BACKGROUND_COLOR,
                    -1,
                )
                cv2.addWeighted(overlay, 0.7, annotated, 0.3, 0, annotated)
                
                cv2.putText(
                    annotated,
                    text,
                    (text_x, text_y),
                    self.font,
                    TEXT_FONT_SCALE * 0.8,
                    (0, 0, 0),
                    TEXT_THICKNESS,
                )
        
        return annotated
    
    def save_annotated_images(
        self,
        results: List[Dict],
        image_arrays: Dict[str, np.ndarray],
    ) -> None:
        """
        Save annotated images to output directory.
        
        Args:
            results: List of detection results
            image_arrays: Dictionary of image arrays indexed by filename
        """
        logger.info(f"Saving annotated images to: {OUTPUT_IMAGES_DIR}")
        
        for result in results:
            image_id = result["image_id"]
            
            if image_id not in image_arrays:
                logger.warning(f"Image array not found for {image_id}")
                continue
            
            image = image_arrays[image_id]
            detections = result["detections"]
            
            # Annotate image
            annotated = self.annotate_image(
                image,
                detections["people"],
                detections["banners"],
            )
            
            # Save annotated image
            output_path = OUTPUT_IMAGES_DIR / f"annotated_{image_id}"
            cv2.imwrite(str(output_path), annotated)
            logger.info(f"✓ Saved: {output_path.name}")


def main():
    """Annotate all detected images."""
    # Load results
    with open("output/json_results/detections.json") as f:
        results = json.load(f)
    
    annotator = ImageAnnotator()
    
    # Load original images
    image_arrays = {}
    for result in results:
        image_path = Path("images") / result["image_id"]
        if image_path.exists():
            image = cv2.imread(str(image_path))
            if image is not None:
                image_arrays[result["image_id"]] = image
    
    # Save annotated images
    annotator.save_annotated_images(results, image_arrays)
    logger.info("Annotation complete!")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
