"""Test suite for the detection pipeline."""
import json
import pytest
from pathlib import Path
import cv2
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from detection_pipeline import DetectionPipeline
from visualizer import ImageAnnotator
from config import (
    INPUT_IMAGE_DIR,
    OUTPUT_JSON_DIR,
    SUPPORTED_IMAGE_FORMATS,
    MIN_IMAGE_SIZE,
    MAX_IMAGE_SIZE,
)


class TestDetectionPipeline:
    """Test cases for DetectionPipeline class."""
    
    @pytest.fixture
    def pipeline(self):
        """Create a DetectionPipeline instance for testing."""
        with patch('detection_pipeline.yolov5.load'), \
             patch('detection_pipeline.easyocr.Reader'):
            return DetectionPipeline()
    
    def test_pipeline_initialization(self, pipeline):
        """Test that pipeline initializes correctly."""
        assert pipeline.yolo_model is not None
        assert pipeline.ocr_reader is not None
        assert pipeline.stats["total_images"] == 0
        assert pipeline.stats["processed_images"] == 0
    
    def test_stats_initialization(self, pipeline):
        """Test that statistics are initialized properly."""
        assert isinstance(pipeline.stats, dict)
        assert "total_images" in pipeline.stats
        assert "processed_images" in pipeline.stats
        assert "corrupt_images" in pipeline.stats
        assert "total_people" in pipeline.stats
        assert "total_banners" in pipeline.stats
    
    def test_load_valid_image(self, pipeline):
        """Test loading a valid image."""
        # Create a test image
        test_image = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
        test_path = Path("test_image.jpg")
        
        try:
            cv2.imwrite(str(test_path), test_image)
            result = pipeline.load_image(test_path)
            
            assert result is not None
            loaded_image, original_size = result
            assert loaded_image.shape[2] == 3  # BGR
            assert original_size == (640, 480)
        finally:
            if test_path.exists():
                test_path.unlink()
    
    def test_load_invalid_image_path(self, pipeline):
        """Test loading a non-existent image."""
        result = pipeline.load_image(Path("non_existent.jpg"))
        assert result is None
    
    def test_load_undersized_image(self, pipeline):
        """Test that undersized images are rejected."""
        # Create a very small image
        small_image = np.random.randint(0, 256, (50, 50, 3), dtype=np.uint8)
        test_path = Path("small_test_image.jpg")
        
        try:
            cv2.imwrite(str(test_path), small_image)
            result = pipeline.load_image(test_path)
            assert result is None
        finally:
            if test_path.exists():
                test_path.unlink()
    
    def test_detect_people_empty_image(self, pipeline):
        """Test people detection on an empty image."""
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        with patch.object(pipeline.yolo_model, '__call__') as mock_yolo:
            # Mock YOLO to return no detections
            mock_results = Mock()
            mock_results.xyxy = [np.array([])]
            mock_yolo.return_value = mock_results
            
            detections = pipeline.detect_people(test_image)
            assert detections == []
    
    def test_detect_text_empty_image(self, pipeline):
        """Test text detection on an empty image."""
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        with patch.object(pipeline.ocr_reader, 'readtext') as mock_ocr:
            mock_ocr.return_value = []
            detections = pipeline.detect_text(test_image)
            assert detections == []
    
    def test_get_statistics(self, pipeline):
        """Test statistics calculation."""
        # Mock some data
        pipeline.stats["total_images"] = 5
        pipeline.stats["processed_images"] = 5
        pipeline.stats["total_people"] = 10
        pipeline.stats["total_banners"] = 3
        pipeline.stats["people_confidence"] = [0.9, 0.85, 0.92, 0.88, 0.91]
        pipeline.stats["banners_confidence"] = [0.95, 0.87, 0.93]
        pipeline.stats["people_per_image"] = [2, 1, 3, 2, 2]
        pipeline.stats["banners_per_image"] = [1, 0, 1, 1, 0]
        
        stats = pipeline.get_statistics()
        
        assert stats["summary"]["total_images_scanned"] == 5
        assert stats["summary"]["total_images_processed"] == 5
        assert stats["summary"]["total_people_detected"] == 10
        assert stats["summary"]["total_banners_detected"] == 3
        
        assert stats["averages"]["people_per_image"] == 2.0
        assert stats["averages"]["banners_per_image"] == 0.6
        
        assert stats["extremes"]["max_people_in_image"] == 3
        assert stats["extremes"]["min_people_in_image"] == 1
        assert stats["extremes"]["max_banners_in_image"] == 1
        assert stats["extremes"]["min_banners_in_image"] == 0


class TestImageAnnotator:
    """Test cases for ImageAnnotator class."""
    
    @pytest.fixture
    def annotator(self):
        """Create an ImageAnnotator instance for testing."""
        return ImageAnnotator()
    
    @pytest.fixture
    def test_image(self):
        """Create a test image."""
        return np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
    
    def test_annotator_initialization(self, annotator):
        """Test that annotator initializes correctly."""
        assert annotator.font == cv2.FONT_HERSHEY_SIMPLEX
    
    def test_draw_bbox(self, annotator, test_image):
        """Test drawing a bounding box."""
        original_image = test_image.copy()
        annotator.draw_bbox(test_image, 50, 50, 150, 150, (0, 255, 0))
        
        # Check that image was modified
        assert not np.array_equal(original_image, test_image)
    
    def test_draw_bbox_with_label(self, annotator, test_image):
        """Test drawing a bounding box with label."""
        original_image = test_image.copy()
        annotator.draw_bbox(
            test_image, 50, 50, 150, 150, (0, 255, 0),
            label="Test", confidence=0.95
        )
        
        # Check that image was modified
        assert not np.array_equal(original_image, test_image)
    
    def test_annotate_image_with_detections(self, annotator, test_image):
        """Test annotating image with detections."""
        people = [
            {"x_min": 50, "y_min": 50, "x_max": 150, "y_max": 200, "confidence": 0.95}
        ]
        banners = [
            {"x_min": 10, "y_min": 400, "x_max": 300, "y_max": 450, "confidence": 0.88, "text": "Test Banner"}
        ]
        
        annotated = annotator.annotate_image(test_image, people, banners)
        
        # Check that output is an image
        assert isinstance(annotated, np.ndarray)
        assert annotated.shape == test_image.shape
    
    def test_annotate_empty_detections(self, annotator, test_image):
        """Test annotating image with no detections."""
        annotated = annotator.annotate_image(test_image, [], [])
        
        # Image should be unchanged but as a copy
        assert np.array_equal(annotated, test_image)


class TestIntegration:
    """Integration tests for the complete pipeline."""
    
    def test_detection_output_format(self):
        """Test that detection output matches expected format."""
        # Mock detection result
        result = {
            "image_id": "test.jpg",
            "image_size": {"width": 640, "height": 480},
            "detections": {
                "people": [
                    {"x_min": 34, "y_min": 50, "x_max": 120, "y_max": 310, "confidence": 0.95}
                ],
                "banners": [
                    {"x_min": 50, "y_min": 400, "x_max": 400, "y_max": 480, "confidence": 0.92, "text": "Welcome"}
                ]
            }
        }
        
        # Validate structure
        assert "image_id" in result
        assert "detections" in result
        assert "people" in result["detections"]
        assert "banners" in result["detections"]
        
        # Validate person detection
        person = result["detections"]["people"][0]
        assert all(k in person for k in ["x_min", "y_min", "x_max", "y_max", "confidence"])
        
        # Validate banner detection
        banner = result["detections"]["banners"][0]
        assert all(k in banner for k in ["x_min", "y_min", "x_max", "y_max", "confidence", "text"])
    
    def test_statistics_output_format(self):
        """Test that statistics output matches expected format."""
        stats = {
            "summary": {
                "total_images_scanned": 5,
                "total_images_processed": 5,
                "corrupt_images_count": 0,
                "total_people_detected": 15,
                "total_banners_detected": 8,
            },
            "averages": {
                "people_per_image": 3.0,
                "banners_per_image": 1.6,
                "people_confidence": 0.92,
                "banners_confidence": 0.89,
            },
            "extremes": {
                "max_people_in_image": 5,
                "min_people_in_image": 2,
                "max_banners_in_image": 3,
                "min_banners_in_image": 0,
            },
            "corrupt_images": [],
        }
        
        # Validate structure
        assert "summary" in stats
        assert "averages" in stats
        assert "extremes" in stats
        assert "corrupt_images" in stats
        
        # Validate all required keys
        required_keys = {
            "summary": ["total_images_scanned", "total_images_processed", "total_people_detected"],
            "averages": ["people_per_image", "banners_per_image"],
            "extremes": ["max_people_in_image", "min_people_in_image"],
        }
        
        for section, keys in required_keys.items():
            for key in keys:
                assert key in stats[section]


class TestJSONValidity:
    """Test JSON output validity."""
    
    def test_detection_json_valid(self):
        """Test that detection JSON is valid."""
        detection_json = {
            "image_id": "test.jpg",
            "detections": {
                "people": [],
                "banners": []
            }
        }
        
        # Should be JSON serializable
        json_str = json.dumps(detection_json)
        parsed = json.loads(json_str)
        assert parsed == detection_json
    
    def test_statistics_json_valid(self):
        """Test that statistics JSON is valid."""
        stats_json = {
            "summary": {
                "total_images_scanned": 0,
                "total_people_detected": 0,
            },
            "averages": {
                "people_per_image": 0.0,
            }
        }
        
        # Should be JSON serializable
        json_str = json.dumps(stats_json)
        parsed = json.loads(json_str)
        assert parsed == stats_json


# Pytest configuration
@pytest.fixture(scope="session")
def test_config():
    """Session-wide test configuration."""
    return {
        "test_images_dir": INPUT_IMAGE_DIR,
        "output_dir": OUTPUT_JSON_DIR,
    }


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
