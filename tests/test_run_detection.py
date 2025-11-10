import json
import os
from pathlib import Path
import subprocess


def test_run_mock(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    images_dir = repo_root / 'images'
    out_dir = tmp_path / 'out'
    out_dir.mkdir()
    cmd = ['python', str(repo_root / 'run_detection.py'), '--images', str(images_dir), '--output', str(out_dir), '--mock']
    res = subprocess.run(cmd, check=True)
    results_json = out_dir / 'results.json'
    assert results_json.exists()
    data = json.loads(results_json.read_text(encoding='utf-8'))
    assert 'results' in data and 'stats' in data
    # annotated images
    imgs = out_dir / 'output_images'
    assert imgs.exists()
    # basic stats sanity
    assert data['stats']['total_images'] >= 0
