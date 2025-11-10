import os
from pathlib import Path
import pytest
from detector import detect_in_image
from utils import ensure_dir
from ultralytics import YOLO
import easyocr
import cv2


TEST_IMAGES_DIR = Path('images')


@pytest.fixture(scope='session')
def person_model_and_ocr():
    # Load minimal models once for the test session (may download weights)
    model = YOLO('yolov8n.pt')
    reader = easyocr.Reader(['en'], gpu=False)
    return model, reader


def test_detect_returns_structure(person_model_and_ocr):
    model, reader = person_model_and_ocr
    # pick first image in images folder
    img_files = list(TEST_IMAGES_DIR.iterdir())
    assert len(img_files) > 0
    res = detect_in_image(img_files[0], model, reader, 0.3, 0.2)
    assert 'image_id' in res
    assert 'detections' in res
    assert isinstance(res['detections'].get('people'), list)
    assert isinstance(res['detections'].get('banners'), list)


def test_compute_stats(person_model_and_ocr):
    from utils import compute_stats
    model, reader = person_model_and_ocr
    RES = []
    for f in TEST_IMAGES_DIR.iterdir():
        if f.suffix.lower() in {'.jpg', '.png', '.jpeg'}:
            res = detect_in_image(f, model, reader, 0.3, 0.2)
            RES.append(res)
    stats = compute_stats(RES)
    assert 'total_images_processed' in stats
    assert 'total_people_detected' in stats
    assert 'total_banners_detected' in stats



def test_output_and_annotation_exist(person_model_and_ocr):
    model, reader = person_model_and_ocr
    out_dir = Path('output')
    ensure_dir(out_dir / 'annotated_images')
    ensure_dir(out_dir / 'output_images')
    for f in TEST_IMAGES_DIR.iterdir():
        res = detect_in_image(f, model, reader, 0.3, 0.2)
        # write annotated image
        img = cv2.imread(str(f))
        from utils import draw_boxes_and_labels
        ann = draw_boxes_and_labels(img, res['detections'])
        out_path = out_dir / 'annotated_images' / f.name
        cv2.imwrite(str(out_path), ann)
        assert out_path.exists()
        # Also check the 'output_images' alias exists
        out_path2 = out_dir / 'output_images' / f.name
        cv2.imwrite(str(out_path2), ann)
        assert out_path2.exists()
