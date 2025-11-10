import json
from pathlib import Path
import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--json_dir', default='output/json')
    args = parser.parse_args()
    p = Path(args.json_dir)
    res = []
    for f in p.glob('*.json'):
        try:
            data = json.loads(f.read_text(encoding='utf-8'))
            res.append(data)
        except Exception as e:
            print(f"Skipping {f.name} due to parsing error: {e}")
    print(json.dumps({'num_json': len(res)}, indent=2))


if __name__ == '__main__':
    main()
