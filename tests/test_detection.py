from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import io

from src.detector import Detector


def test_ocr_detects_text(tmp_path):
    # Create an image with text (banner)
    img = Image.new('RGB', (400, 100), color=(255,255,255))
    d = ImageDraw.Draw(img)
    # Use a default font
    d.text((10, 25), "Hello World", fill=(0,0,0))
    file_path = tmp_path / "banner.png"
    img.save(file_path)

    detector = Detector(people_conf=0.4, banner_conf=0.2, device='cpu')
    res = detector.process_image(file_path)
    banners = res['detections']['banners']
    # We expect at least one recognition containing 'Hello' or 'hello'
    assert any(('hello' in (b['text'] or '').lower() or 'world' in (b['text'] or '').lower()) for b in banners)


def test_people_detection_empty(tmp_path):
    # a plain image should have zero people
    img = Image.new('RGB', (200, 200), color=(0,128,255))
    file_path = tmp_path / "blank.png"
    img.save(file_path)

    detector = Detector(people_conf=0.4, banner_conf=0.2, device='cpu')
    res = detector.process_image(file_path)
    people = res['detections']['people']
    assert isinstance(people, list)
    assert len(people) == 0
