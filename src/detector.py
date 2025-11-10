"""
Person and Banner/Text detection using YOLOv8 + EasyOCR.
Generates JSON per image and annotated images. Configurable confidence thresholds.
"""
from pathlib import Path
import json
import logging
import cv2
import numpy as np
from typing import List, Dict, Tuple


class Detector:
    def __init__(self, people_conf=.5, banner_conf=.5, device='cpu'):
        # lazy import ultralytics to avoid hard dependency at module import time
        try:
            from ultralytics import YOLO
        except Exception:
            YOLO = None
        self._YOLO = YOLO
        self.people_conf = float(people_conf)
        self.banner_conf = float(banner_conf)
        self.device = device
        self._yolo_model = None
        # easyocr reader imported lazily
        self._easyo_reader = None
        self._tv_model = None
        self._use_ultralytics = True

    def _load_yolo(self):
        if self._yolo_model is None:
            if self._YOLO is None:
                raise RuntimeError('ultralytics not installed')
            # Use the lightweight model by default. Wrap in try/except to fall back.
            try:
                self._yolo_model = self._YOLO('yolov8n.pt')
                if self.device == 'cpu':
                    self._yolo_model.to('cpu')
            except Exception as e:
                # On some torch versions, loading can fail. Fall back to torchvision.
                logging.warning(f"ultralytics YOLO load failed - falling back to torchvision: {e}")
                self._yolo_model = None
                self._use_ultralytics = False

    def _load_easyocr(self):
        if self._easyo_reader is None:
            import easyocr
            # only English by default — can be extended
            self._easyo_reader = easyocr.Reader(['en'], gpu=(self.device != 'cpu'))

    def _load_torchvision(self):
        if self._tv_model is None:
            try:
                import torchvision
                import torch
                self._tv_model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
                self._tv_model.eval()
                # CPU is default
                if self.device == 'cpu':
                    self._tv_model.to('cpu')
            except Exception as e:
                raise RuntimeError(f"Failed to load torchvision detection model: {e}")

    def detect_people(self, image: np.ndarray) -> List[Dict]:
        """Return list of people detections: x_min,y_min,x_max,y_max,confidence"""
        # Try ultralytics YOLO first; if it fails, fall back to torchvision detector
        if self._use_ultralytics:
            try:
                self._load_yolo()
            except RuntimeError:
                self._use_ultralytics = False

        if self._use_ultralytics and self._yolo_model is not None:
            results = self._yolo_model(image)[0]
            people = []
            for r in results.boxes.data.cpu().numpy():
                x1, y1, x2, y2, conf, cls = r
                # class 0 in COCO is 'person' in YOLOv8
                if int(cls) == 0 and conf >= self.people_conf:
                    people.append({
                        'x_min': int(x1),
                        'y_min': int(y1),
                        'x_max': int(x2),
                        'y_max': int(y2),
                        'confidence': float(conf)
                    })
            return people

        # Torchvision fallback
        people = []
        self._load_torchvision()
        import torch
        # torchvision expects a [C,H,W] tensor in 0-1 float
        img_t = torch.from_numpy(image).permute(2, 0, 1).float() / 255.0
        with torch.no_grad():
            out = self._tv_model([img_t])[0]
        boxes = out['boxes'].cpu().numpy() if 'boxes' in out else []
        scores = out['scores'].cpu().numpy() if 'scores' in out else []
        labels = out['labels'].cpu().numpy() if 'labels' in out else []
        for (x1, y1, x2, y2), score, label in zip(boxes, scores, labels):
            # In COCO, person class label is 1
            if int(label) == 1 and float(score) >= self.people_conf:
                people.append({
                    'x_min': int(x1),
                    'y_min': int(y1),
                    'x_max': int(x2),
                    'y_max': int(y2),
                    'confidence': float(score)
                })
        return people

    def detect_banners(self, image: np.ndarray) -> List[Dict]:
        """Use EasyOCR to detect text regions and extract text. Return boxes & confidence & text"""
        self._load_easyocr()
        results = self._easyo_reader.readtext(image)
        banners = []
        for bbox, text, conf in results:
            if conf >= self.banner_conf:
                # bbox is 4 points: we compute bbox extents
                xs = [int(p[0]) for p in bbox]
                ys = [int(p[1]) for p in bbox]
                x_min, x_max = min(xs), max(xs)
                y_min, y_max = min(ys), max(ys)
                banners.append({
                    'x_min': int(x_min),
                    'y_min': int(y_min),
                    'x_max': int(x_max),
                    'y_max': int(y_max),
                    'confidence': float(conf),
                    'text': text
                })
        return banners

    def annotate_image(self, image: np.ndarray, people: List[Dict], banners: List[Dict]) -> np.ndarray:
        out = image.copy()
        for p in people:
            cv2.rectangle(out, (p['x_min'], p['y_min']), (p['x_max'], p['y_max']), (255, 0, 0), 2)
            cv2.putText(out, f"Person: {p['confidence']:.2f}", (p['x_min'], p['y_min']-6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,0,0), 1)
        for b in banners:
            cv2.rectangle(out, (b['x_min'], b['y_min']), (b['x_max'], b['y_max']), (0, 255, 0), 2)
            text = b['text'] if isinstance(b['text'], str) else str(b['text'])
            cv2.putText(out, f"{text} ({b['confidence']:.2f})", (b['x_min'], b['y_min']-8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)
        return out

    def process_image(self, image_path: Path) -> Dict:
        # read image and run detectors
        import os
        image = cv2.imread(str(image_path))
        if image is None:
            logging.warning(f"Failed to open image {image_path}")
            return {'image_id': image_path.name, 'detections': {'people': [], 'banners': []}, 'error': 'corrupt_or_unreadable'}
        # convert to RGB for easyocr
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        people = self.detect_people(rgb)
        banners = self.detect_banners(rgb)
        return {'image_id': image_path.name, 'detections': {'people': people, 'banners': banners}}
