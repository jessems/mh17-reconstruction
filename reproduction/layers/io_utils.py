import csv
import json
import numpy as np


def simple(v):
    if isinstance(v, np.ndarray):
        return simple(v.tolist())
    if isinstance(v, (float, np.floating)):
        return round(float(v), 9) or 0.0
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, dict):
        return {k: simple(t) for k, t in v.items()}
    if isinstance(v, (tuple, list)):
        return [simple(t) for t in v]
    return v


def document(path, data):
    path.write_text(json.dumps(simple(data), allow_nan=False, indent=2) + '\n', encoding='utf8')


def table(path, rows):
    with path.open('w', encoding='utf8', newline='') as file:
        writer = csv.DictWriter(file, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(simple(rows))
