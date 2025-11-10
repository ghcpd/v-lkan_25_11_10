import os
import json
from pathlib import Path
from typing import Dict, Any, List

import cv2
import numpy as np


def ensure_dir(path: Path):
    os.makedirs(path, exist_ok=True)


def load_image(image_path: Path):
    img = cv2.imread(str(image_path))
    return img


def save_json(data: Any, out_path: Path):
    ensure_dir(out_path.parent)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def draw_boxes_and_labels(image: np.ndarray, detections: Dict[str, List[Dict[str, Any]]]):
    img = image.copy()
    # People - green boxes
    for p in detections.get('people', []):
        x_min, y_min, x_max, y_max = p['x_min'], p['y_min'], p['x_max'], p['y_max']
        cv2.rectangle(img, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
        label = f"Person: {p['confidence']:.2f}"
        cv2.putText(img, label, (x_min, y_min - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    # Banners - blue boxes and overlay text
    for b in detections.get('banners', []):
        x_min, y_min, x_max, y_max = b['x_min'], b['y_min'], b['x_max'], b['y_max']
        cv2.rectangle(img, (x_min, y_min), (x_max, y_max), (255, 0, 0), 2)
        label = f"{b.get('text', '')} ({b['confidence']:.2f})"
        cv2.putText(img, label, (x_min, y_min - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 0, 0), 1)

    return img


def compute_stats(results_list: List[Dict[str, Any]]):
    num_images = len(results_list)
    total_people = 0
    total_banners = 0
    people_conf_sum = 0.0
    banners_conf_sum = 0.0
    people_counts = []
    banners_counts = []

    for res in results_list:
        people = res['detections'].get('people', [])
        banners = res['detections'].get('banners', [])
        pcount = len(people)
        bcount = len(banners)
        people_counts.append(pcount)
        banners_counts.append(bcount)
        total_people += pcount
        total_banners += bcount
        for p in people:
            people_conf_sum += p.get('confidence', 0.0)
        for b in banners:
            banners_conf_sum += b.get('confidence', 0.0)

    stats = {
        'total_images_processed': num_images,
        'total_people_detected': total_people,
        'total_banners_detected': total_banners,
        'avg_people_per_image': total_people / num_images if num_images else 0.0,
        'avg_banners_per_image': total_banners / num_images if num_images else 0.0,
        'avg_confidence_people': (people_conf_sum / total_people) if total_people else 0.0,
        'avg_confidence_banners': (banners_conf_sum / total_banners) if total_banners else 0.0,
        'max_people_in_image': max(people_counts) if people_counts else 0,
        'min_people_in_image': min(people_counts) if people_counts else 0,
        'max_banners_in_image': max(banners_counts) if banners_counts else 0,
        'min_banners_in_image': min(banners_counts) if banners_counts else 0,
    }
    return stats
