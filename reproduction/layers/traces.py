"""Compare the new points to earlier outlines, only after fitting the cameras."""

import json

import numpy as np

from .io_utils import document, table


def signed_distance(xy, polygon):
    """Closest segment distance with even–odd sign. Positive means inside."""
    a = polygon
    b = np.roll(a, -1, axis=0)
    v = b - a
    lengths = np.sum(v * v, axis=1)
    t = np.clip(np.sum(v * (xy - a), axis=1) / np.maximum(lengths, 1e-12), 0, 1)
    nearest = np.min(np.linalg.norm(a + t[:, None] * v - xy, axis=1))
    m = (a[:, 1] > xy[1]) != (b[:, 1] > xy[1])
    crossing = a[m, 0] + (xy[1] - a[m, 1]) * v[m, 0] / v[m, 1]
    return nearest if np.sum(crossing > xy[0]) % 2 else -nearest


def trace_comparison(root, design, points, out):
    def raw(k):
        return json.loads((root / (k + '.json')).read_text(encoding='utf8'))

    extra = raw('evidence/retrace/readings')['readers']
    first = raw('src/census-rims')['T02']
    centres = raw('evidence/assembly/features')['T02']['obs']
    table_rows, draw = [], {}
    for j, v in enumerate(['J007', 'J012', 'J015']):
        origin = np.array(design['frames'][v]['crop_xywh'][:2])
        draw[v] = {}
        traces = {
            'earlier': np.rint(np.array(centres[v]) * 2.25) + np.array(first[j]) - [110, 90],
            **{s: np.array(extra[s]['T02'][v]['outline']) for s in ['readerA', 'readerB']},
        }
        for key, poly in traces.items():
            draw[v][key] = poly - origin
            for mark in ('U', 'G', 'D'):
                dist = signed_distance(np.array(points[v][mark]), poly - origin)
                table_rows.append(
                    dict(photo=v, trace=key, point=mark, signed_pixels=dist, inside=dist > 0)
                )
    table(out / 'trace-test.csv', table_rows)
    document(out / 'outlines.json', draw)
