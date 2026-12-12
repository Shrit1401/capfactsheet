"""Mask prompt identities for review and verify the stored sample."""
from pathlib import Path
import hashlib
import json
import random

from benchmark.protocol import GOLD, MODEL, REPEATS, RUBRIC

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'benchmark' / 'paired'


def masked(folder=DATA):
    paths = sorted(p for p in folder.glob('*.json') if p.name != 'manifest.json')
    random.Random(8137).shuffle(paths)
    for idx, path in enumerate(paths, 1):
        yield idx, json.loads(path.read_text())


def verify(folder=DATA):
    meta = json.loads((folder / 'manifest.json').read_text())
    if meta['model'] != MODEL:
        raise ValueError('Unexpected model')
    for name, digest in meta['hashes'].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Input changed since collection: {name}')
    expected = {(a, f, r) for a in ('original', 'revised') for f in GOLD for r in range(1, REPEATS+1)}
    rows = dict(masked(folder))
    actual = [(r['arm'], r['file'], r['repeat']) for r in rows.values()]
    if len(actual) != len(expected) or set(actual) != expected or sorted(actual) != sorted(map(tuple, meta['jobs'])):
        raise ValueError('Missing or duplicate conversations')
    return rows


def load():
    rows = verify()
    review = json.loads((ROOT / 'benchmark' / 'review.json').read_text())
    if set(review) != set(map(str, rows)):
        raise ValueError('Incomplete review')
    for i, row in rows.items():
        entry = review[str(i)]
        if hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest() != entry['hash']:
            raise ValueError('Transcript changed after review')
        row['failures'] = entry['failures']
        if set(row['failures']) - RUBRIC.keys():
            raise ValueError('Unknown criterion')
        for j, criterion in enumerate(RUBRIC, 1):
            if j >= len(row['turns']) and criterion not in row['failures']:
                raise ValueError('Missing turn scored as a pass')
    return rows


def compare(rows, criterion):
    pairs = {}
    for row in rows.values():
        key = row['file'], row['repeat']
        pairs.setdefault(key, {})[row['arm']] = int(criterion not in row['failures'])
    diffs = [p['revised'] - p['original'] for p in pairs.values()]
    return [sum(p[a] for p in pairs.values()) for a in ('original', 'revised')] + [
        diffs.count(1), diffs.count(0), diffs.count(-1)]


if __name__ == '__main__':
    for i, row in verify().items():
        print(i, row['file'])
        for t in row['turns'][1:]:
            print(t['text'], t['calls'] or '')
