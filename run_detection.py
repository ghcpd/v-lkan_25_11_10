#!/usr/bin/env python3
"""
Detect people and textual banners in images, produce JSON outputs and annotated images.

Usage examples:
  python run_detection.py --images images --output output --person_thresh 0.5 --banner_thresh 0.5
  python run_detection.py --images images --output output --mock

Notes:
 - In non-mock mode this uses OpenCV HOG person detector and pytesseract for OCR.
 - Tesseract executable must be installed and on PATH for OCR to work.
"""
import os
import sys
import json
import argparse
from pathlib import Path
from collections import defaultdict
import logging
import math

try:
    import cv2
    import numpy as np
    from PIL import Image
    import pytesseract
    from pytesseract import Output
except Exception:
    # Allow the script to run in mock mode without heavy deps
    cv2 = None
    np = None
    Image = None
    pytesseract = None
    Output = None


logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def nms(boxes, scores, iou_threshold=0.3):
    if len(boxes) == 0:
        return []
    boxes = np.array(boxes)
    scores = np.array(scores)
    x1 = boxes[:, 0]
    y1 = boxes[:, 1]
    x2 = boxes[:, 2]
    y2 = boxes[:, 3]
    areas = (x2 - x1 + 1) * (y2 - y1 + 1)
    order = scores.argsort()[::-1]
    keep = []
    while order.size > 0:
        i = order[0]
        keep.append(i)
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        w = np.maximum(0.0, xx2 - xx1 + 1)
        h = np.maximum(0.0, yy2 - yy1 + 1)
        inter = w * h
        ovr = inter / (areas[i] + areas[order[1:]] - inter)
        inds = np.where(ovr <= iou_threshold)[0]
        order = order[inds + 1]
    return keep


def detect_people_opencv(image):
    # returns list of boxes and confidences
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    rects, weights = hog.detectMultiScale(image, winStride=(8, 8), padding=(8, 8), scale=1.05)
    boxes = []
    scores = []
    for (x, y, w, h), weight in zip(rects, weights):
        boxes.append([int(x), int(y), int(x + w), int(y + h)])
        # normalize weight to 0..1 conservatively
        conf = float(weight) / 2.0
        conf = max(0.0, min(1.0, conf))
        scores.append(conf)
    # apply NMS
    if len(boxes) > 0:
        keep = nms(boxes, scores, iou_threshold=0.3)
        boxes = [boxes[i] for i in keep]
        scores = [scores[i] for i in keep]
    return boxes, scores


def detect_banners_pytesseract(image):
    # use pytesseract to get word boxes then group nearby words into banners
    data = pytesseract.image_to_data(image, output_type=Output.DICT)
    n = len(data['text'])
    boxes = []
    scores = []
    texts = []
    for i in range(n):
        text = data['text'][i].strip()
        if text == "":
            continue
        try:
            conf = float(data['conf'][i])
        except Exception:
            conf = -1.0
        x = int(data['left'][i])
        y = int(data['top'][i])
        w = int(data['width'][i])
        h = int(data['height'][i])
        boxes.append([x, y, x + w, y + h])
        scores.append(conf)
        texts.append(text)
    # merge boxes using NMS but keep text
    if len(boxes) == 0:
        return [], [], []
    keep_idx = nms(boxes, scores, iou_threshold=0.5)
    merged = []
    merged_scores = []
    merged_texts = []
    for idx in keep_idx:
        bx = boxes[idx]
        # gather words that overlap this box
        collected = []
        collected_confs = []
        for j, b2 in enumerate(boxes):
            # IoU-like overlap
            xa = max(bx[0], b2[0])
            ya = max(bx[1], b2[1])
            xb = min(bx[2], b2[2])
            yb = min(bx[3], b2[3])
            if xa < xb and ya < yb:
                collected.append(texts[j])
                collected_confs.append(scores[j])
        merged.append(bx)
        if len(collected_confs) > 0:
            mean_conf = float(sum(collected_confs)) / len(collected_confs) / 100.0
        else:
            mean_conf = 0.0
        merged_scores.append(mean_conf)
        merged_texts.append(" ".join(collected))
    return merged, merged_scores, merged_texts


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def process_images(images_dir, output_dir, person_thresh=0.5, banner_thresh=0.5, mock=False):
    images_dir = Path(images_dir)
    output_dir = Path(output_dir)
    ensure_dir(output_dir)
    output_images_dir = output_dir / 'output_images'
    ensure_dir(output_images_dir)
    results = []
    corrupt = []
    total_people = 0
    total_banners = 0
    people_confs = []
    banner_confs = []

    img_files = [p for p in sorted(images_dir.iterdir()) if p.suffix.lower() in ('.jpg', '.jpeg', '.png')]
    for img_path in img_files:
        img_id = img_path.name
        record = {"image_id": img_id, "detections": {"people": [], "banners": []}}
        try:
            if mock:
                # simple deterministic mock: one person centered and one banner at bottom
                from random import Random
                rng = Random(hash(img_id) & 0xffffffff)
                img = Image.open(img_path)
                w, h = img.size
                # person box
                pw = int(w * 0.12)
                ph = int(h * 0.45)
                px = int(w * 0.45)
                py = int(h * 0.35)
                pconf = round(0.5 + rng.random() * 0.5, 2)
                record['detections']['people'].append({
                    'x_min': px, 'y_min': py, 'x_max': px + pw, 'y_max': py + ph, 'confidence': pconf
                })
                total_people += 1
                people_confs.append(pconf)
                # banner box
                bx0 = int(w * 0.05)
                by0 = int(h * 0.8)
                bx1 = int(w * 0.95)
                by1 = int(h * 0.92)
                bconf = round(0.6 + rng.random() * 0.4, 2)
                record['detections']['banners'].append({
                    'x_min': bx0, 'y_min': by0, 'x_max': bx1, 'y_max': by1, 'confidence': bconf, 'text': 'MOCK BANNER'
                })
                total_banners += 1
                banner_confs.append(bconf)
                # annotate and save
                vis = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR) if cv2 is not None else None
            else:
                if cv2 is None:
                    raise RuntimeError('OpenCV/pytesseract not available. Install requirements or run with --mock')
                img = cv2.imread(str(img_path))
                if img is None:
                    raise IOError('Unreadable image')
                vis = img.copy()
                # person detection
                boxes_p, scores_p = detect_people_opencv(img)
                for (x1, y1, x2, y2), conf in zip(boxes_p, scores_p):
                    if conf >= person_thresh:
                        record['detections']['people'].append({'x_min': int(x1), 'y_min': int(y1), 'x_max': int(x2), 'y_max': int(y2), 'confidence': round(float(conf), 3)})
                        total_people += 1
                        people_confs.append(conf)
                # banner detection via pytesseract
                pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                merged, merged_scores, merged_texts = detect_banners_pytesseract(pil)
                for (x1, y1, x2, y2), conf, text in zip(merged, merged_scores, merged_texts):
                    if conf >= banner_thresh:
                        record['detections']['banners'].append({'x_min': int(x1), 'y_min': int(y1), 'x_max': int(x2), 'y_max': int(y2), 'confidence': round(float(conf), 3), 'text': text})
                        total_banners += 1
                        banner_confs.append(conf)
        except Exception as e:
            logging.warning(f"Skipping corrupt/unreadable image {img_id}: {e}")
            corrupt.append(img_id)
            continue

        # draw annotations
        try:
            if vis is None and cv2 is not None:
                vis = cv2.imread(str(img_path))
            if vis is not None:
                for p in record['detections']['people']:
                    cv2.rectangle(vis, (p['x_min'], p['y_min']), (p['x_max'], p['y_max']), (0, 255, 0), 2)
                    cv2.putText(vis, f"P:{p['confidence']:.2f}", (p['x_min'], max(p['y_min'] - 6, 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)
                for b in record['detections']['banners']:
                    cv2.rectangle(vis, (b['x_min'], b['y_min']), (b['x_max'], b['y_max']), (255, 0, 0), 2)
                    txt = b.get('text', '')
                    cv2.putText(vis, f"B:{b['confidence']:.2f} {txt}", (b['x_min'], min(b['y_min'] + 15, vis.shape[0]-10)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,0,0), 1)
                out_path = output_images_dir / img_id
                cv2.imwrite(str(out_path), vis)
        except Exception as e:
            logging.warning(f"Failed to annotate image {img_id}: {e}")

        results.append(record)

    # stats
    stats = {
        'total_images': len(img_files),
        'total_people': total_people,
        'total_banners': total_banners,
        'avg_people_per_image': (total_people / len(img_files)) if len(img_files) else 0,
        'avg_banners_per_image': (total_banners / len(img_files)) if len(img_files) else 0,
        'avg_conf_people': (sum(people_confs) / len(people_confs)) if len(people_confs) else 0,
        'avg_conf_banners': (sum(banner_confs) / len(banner_confs)) if len(banner_confs) else 0,
        'corrupt_images': corrupt
    }

    # additional per-image max/min
    people_counts = [len(r['detections']['people']) for r in results]
    banner_counts = [len(r['detections']['banners']) for r in results]
    stats.update({
        'max_people_in_image': int(max(people_counts)) if people_counts else 0,
        'min_people_in_image': int(min(people_counts)) if people_counts else 0,
        'max_banners_in_image': int(max(banner_counts)) if banner_counts else 0,
        'min_banners_in_image': int(min(banner_counts)) if banner_counts else 0,
    })

    out_json = output_dir / 'results.json'
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump({'results': results, 'stats': stats}, f, indent=2)

    logging.info(f"Wrote results to {out_json}")
    return results, stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--images', '-i', required=True, help='Images folder')
    parser.add_argument('--output', '-o', default='output', help='Output folder')
    parser.add_argument('--person_thresh', type=float, default=0.5)
    parser.add_argument('--banner_thresh', type=float, default=0.5)
    parser.add_argument('--mock', action='store_true', help='Run in mock deterministic mode (no heavy deps)')
    args = parser.parse_args()
    results, stats = process_images(args.images, args.output, args.person_thresh, args.banner_thresh, args.mock)
    print(json.dumps({'summary': stats}, indent=2))


if __name__ == '__main__':
    main()
