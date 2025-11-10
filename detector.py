import os
import json
import argparse
import yaml
from pathlib import Path
from typing import List, Tuple, Dict, Any

import cv2
import numpy as np
import torch
from ultralytics import YOLO
import easyocr

from utils import (load_image, draw_boxes_and_labels, ensure_dir, save_json,
                   compute_stats)


def detect_in_image(image_path: Path, person_model, ocr_reader,
                    person_threshold: float, banner_threshold: float,
                    max_dim:int=1024) -> Dict[str, Any]:
    img = load_image(image_path)
    if img is None:
        raise ValueError(f"Unable to load image: {image_path}")

    # Resize large images to max dimension 1024 for speed and stability
    h, w = img.shape[:2]
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))

    # Person detection via YOLOv8
    people_detections = []
    results = person_model(img)
    # results[0].boxes.xyxy, .conf, .cls
    for r in results:
        boxes = r.boxes
        if boxes is None:
            continue
        for box, conf, cls in zip(boxes.xyxy.tolist(), boxes.conf.tolist(), boxes.cls.tolist()):
            cls = int(cls)
            # COCO class 0 == person
            if cls == 0 and conf >= person_threshold:
                x_min, y_min, x_max, y_max = map(int, box)
                people_detections.append({
                    "x_min": x_min,
                    "y_min": y_min,
                    "x_max": x_max,
                    "y_max": y_max,
                    "confidence": float(conf),
                })

    # Text detection via easyocr
    banners = []
    # easyocr expects RGB images in numpy
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    ocr_results = ocr_reader.readtext(rgb)
    for bbox, text, conf in ocr_results:
        if conf >= banner_threshold:
            # bbox is 4 points, take min/max
            xs = [int(p[0]) for p in bbox]
            ys = [int(p[1]) for p in bbox]
            x_min, y_min, x_max, y_max = min(xs), min(ys), max(xs), max(ys)
            banners.append({
                "x_min": x_min,
                "y_min": y_min,
                "x_max": x_max,
                "y_max": y_max,
                "confidence": float(conf),
                "text": text,
            })

    return {
        "image_id": image_path.name,
        "detections": {
            "people": people_detections,
            "banners": banners,
        }
    }


def main():
    parser = argparse.ArgumentParser(description="Detect people and banners in images")
    parser.add_argument("--images_dir", default="images", type=str,
                        help="Input images folder")
    parser.add_argument("--output_dir", default="output", type=str,
                        help="Output folder for json and annotated images")
    parser.add_argument("--person_threshold", default=0.5, type=float,
                        help="Confidence threshold for person detection")
    parser.add_argument("--banner_threshold", default=0.4, type=float,
                        help="Confidence threshold for banner/text detection")
    parser.add_argument("--max_dim", default=1024, type=int,
                        help="Maximum image dimension for resizing (preserve aspect)")
    parser.add_argument("--device", default=None, type=str,
                        help="Device to run model on, e.g., 'cpu' or 'cuda' (auto if None)")
    args = parser.parse_args()

    # Try read config.yaml if present for defaults
    config_path = Path('config.yaml')
    if config_path.exists():
        try:
            with open(config_path, 'r') as cf:
                conf = yaml.safe_load(cf)
                if not args.images_dir or args.images_dir == 'images':
                    args.images_dir = conf.get('images_dir', args.images_dir)
                if not args.output_dir or args.output_dir == 'output':
                    args.output_dir = conf.get('output_dir', args.output_dir)
                if args.person_threshold == 0.5:
                    args.person_threshold = conf.get('person_threshold', args.person_threshold)
                if args.banner_threshold == 0.4:
                    args.banner_threshold = conf.get('banner_threshold', args.banner_threshold)
        except Exception:
            # If config can't be read, continue with defaults/args
            pass

    images_dir = Path(args.images_dir)
    output_dir = Path(args.output_dir)
    ensure_dir(output_dir / "json")
    ensure_dir(output_dir / "annotated_images")
    ensure_dir(output_dir / "output_images")

    # Initialize models
    print("Loading models...")
    # Set device for YOLO model; let ultralytics decide if not provided
    person_model = YOLO('yolov8n.pt')  # will auto-download
    if args.device:
        try:
            person_model.to(args.device)
        except Exception:
            pass
    ocr_gpu = torch.cuda.is_available() if args.device is None else (args.device.startswith('cuda') if args.device else False)
    ocr_reader = easyocr.Reader(['en'], gpu=ocr_gpu)

    results_list = []
    corrupted = []
    for f in images_dir.iterdir():
        if f.suffix.lower() not in {'.jpg', '.jpeg', '.png'}:
            continue
        try:
            res = detect_in_image(f, person_model, ocr_reader,
                                  args.person_threshold, args.banner_threshold,
                                  args.max_dim)
        except Exception as e:
            print(f"Skipping {f.name} due to error: {e}")
            corrupted.append(str(f.name))
            continue

        results_list.append(res)

        # Save JSON per-image
        save_json(res, output_dir / 'json' / f"{f.stem}.json")

        # Annotate and save image
        img = load_image(f)
        annotated = draw_boxes_and_labels(img, res['detections'])
    cv2.imwrite(str(output_dir / 'annotated_images' / f.name), annotated)
    # Also save to the user-specified `output_images/` folder for convenience
    cv2.imwrite(str(output_dir / 'output_images' / f.name), annotated)

    # Compute overall statistics
    stats = compute_stats(results_list)
    stats['num_images_processed'] = len(results_list)
    stats['corrupt_images'] = corrupted
    save_json(stats, output_dir / 'summary_stats.json')
    # Save a small log file with list of corrupted images
    if corrupted:
        with open(output_dir / 'corrupt_images.txt', 'w', encoding='utf-8') as cf:
            cf.write('\n'.join(corrupted))
    print("Done. Outputs saved to:", output_dir)


if __name__ == '__main__':
    main()
