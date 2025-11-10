import threading
from pathlib import Path
from detector import detect_in_image
from ultralytics import YOLO
import easyocr
from utils import ensure_dir
import cv2


def _worker(image_path, model, reader, out_dir):
    # To avoid sharing model objects across threads (which is not thread-safe for ultralytics),
    # instantiate a fresh model in each thread.
    from ultralytics import YOLO as _YOLO
    import easyocr as _easyocr
    _model = _YOLO('yolov8n.pt')
    _reader = _easyocr.Reader(['en'], gpu=False)
    res = detect_in_image(image_path, _model, _reader, 0.3, 0.2)
    # Write a quick annotated file to check persistent writes
    img = cv2.imread(str(image_path))
    from utils import draw_boxes_and_labels, save_json
    ann = draw_boxes_and_labels(img, res['detections'])
    out_path = out_dir / 'annotated_images' / image_path.name
    ensure_dir(out_dir / 'annotated_images')
    cv2.imwrite(str(out_path), ann)
    save_json(res, out_dir / 'json' / f"{image_path.stem}.json")


def test_concurrent_processing():
    model = YOLO('yolov8n.pt')
    reader = easyocr.Reader(['en'], gpu=False)
    images_dir = Path('images')
    out_dir = Path('output_concurrent')
    ensure_dir(out_dir)
    threads = []
    for f in images_dir.iterdir():
        if f.suffix.lower() in {'.jpg', '.png', '.jpeg'}:
            t = threading.Thread(target=_worker, args=(f, model, reader, out_dir))
            threads.append(t)
            t.start()
    for t in threads:
        t.join()
    # Check that outputs exist
    for f in images_dir.iterdir():
        if f.suffix.lower() in {'.jpg', '.png', '.jpeg'}:
            assert (out_dir / 'annotated_images' / f.name).exists()
            assert (out_dir / 'json' / f"{f.stem}.json").exists()
