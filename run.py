"""
Entry point for the detection pipeline. Process images, save annotated images, and produce JSON output.
"""
from pathlib import Path
import argparse
import json
import logging
from src.detector import Detector
import cv2
import numpy as np


def parse_args():
    parser = argparse.ArgumentParser(description='Detect people and banners in images')
    parser.add_argument('--input', '-i', type=str, default='images', help='Input images folder')
    parser.add_argument('--output', '-o', type=str, default='output', help='Output folder for json and annotated images')
    parser.add_argument('--people-thresh', type=float, default=0.5, help='People detection confidence threshold')
    parser.add_argument('--banner-thresh', type=float, default=0.5, help='Banner text detection threshold')
    parser.add_argument('--device', type=str, default='cpu', help='device for models: cpu or gpu')
    parser.add_argument('--workers', type=int, default=1, help='parallel workers (not used currently)')
    return parser.parse_args()


def main():
    args = parse_args()
    logging.basicConfig(level=logging.INFO)
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    annotated_dir = output_dir / 'output_images'
    annotated_dir.mkdir(parents=True, exist_ok=True)
    json_out = output_dir / 'detection_results.json'

    detector = Detector(people_conf=args.people_thresh, banner_conf=args.banner_thresh, device=args.device)

    results = []
    images = list(input_dir.glob('**/*.[jp][pn]g'))
    # fallback: run more accepted suffix checks
    if not images:
        images = list(input_dir.glob('**/*.jpg')) + list(input_dir.glob('**/*.png'))

    for image_path in images:
        res = detector.process_image(image_path)
        results.append(res)
        # write per-image JSON as well
        per_image_file = output_dir / f"{image_path.stem}.json"
        with open(per_image_file, 'w', encoding='utf8') as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
        # annotate if valid
        if 'error' not in res:
            # load original for annotation
            image = cv2.imread(str(image_path))
            annotated = detector.annotate_image(image, res['detections']['people'], res['detections']['banners'])
            cv2.imwrite(str(annotated_dir / image_path.name), annotated)

    # write combined JSON
    with open(json_out, 'w', encoding='utf8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    # compute statistics
    stats = compute_stats(results)
    with open(output_dir / 'summary.json', 'w', encoding='utf8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    logging.info(f"Processed {len(results)} images. stats written to {output_dir}")


def compute_stats(results):
    num_images = len(results)
    total_people = 0
    total_banner = 0
    people_confs = []
    banner_confs = []
    people_per_image = []
    banner_per_image = []
    for r in results:
        people = r['detections'].get('people', [])
        banners = r['detections'].get('banners', [])
        people_per_image.append(len(people))
        banner_per_image.append(len(banners))
        total_people += len(people)
        total_banner += len(banners)
        for p in people:
            people_confs.append(p['confidence'])
        for b in banners:
            banner_confs.append(b['confidence'])

    stats = {
        'total_images': num_images,
        'total_people': total_people,
        'total_banners': total_banner,
        'avg_people_per_image': (sum(people_per_image) / num_images) if num_images else 0.0,
        'avg_banners_per_image': (sum(banner_per_image) / num_images) if num_images else 0.0,
        'avg_confidence_people': (sum(people_confs) / len(people_confs)) if people_confs else 0.0,
        'avg_confidence_banners': (sum(banner_confs) / len(banner_confs)) if banner_confs else 0.0,
        'max_people_in_image': max(people_per_image) if people_per_image else 0,
        'min_people_in_image': min(people_per_image) if people_per_image else 0,
        'max_banners_in_image': max(banner_per_image) if banner_per_image else 0,
        'min_banners_in_image': min(banner_per_image) if banner_per_image else 0
    }
    return stats


if __name__ == '__main__':
    main()
