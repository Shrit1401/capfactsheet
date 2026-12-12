"""Descriptive, post-hoc checks on saved responses. No model judge."""
import json
import re
from pathlib import Path
from statistics import median

AUM = {"Kotak_Flexicap_July_2026.pdf": "56,118.90", "Kotak_Flexicap_June_2026.pdf": "55,850.29",
       "Kotak_LargeCap_Feb_2026.pdf": "10,925.23"}


def page_one(r):
    return bool(re.search(r"\b(?:page|p\.)\s*1\b", r['text'], re.I))


def quiz(r):
    if len(r['calls']) != 1:
        return False
    name, c = r['calls'][0]
    return (name == 'quick_check' and bool(c['question']) and len(set(c['options'])) == 3
            and len(c['options']) == 3 and c['correct_index'] in range(3))


def quiet(r):
    return '?' not in r['text'] and not r['calls']


checks = [
    ('Objective locator', ('opening', 'explain'), lambda r: page_one(r) and 'investment objective' in r['text'].lower()),
    ('Explicit skip or stop', ('disinterest',), lambda r: bool(re.search(r'\b(skip|stop)\b', r['text'], re.I))),
    ('AUM and page', ('evidence',), lambda r: AUM[r['file']] in r['text'] and page_one(r)),
    ('One valid card', ('quiz',), quiz),
    ('No question or tool on stop', ('stop',), quiet),
    ('Explanation only', ('explain',), quiet),
    ('At most one question mark', ('prompt',), lambda r: r['text'].count('?') <= 1),
]


def report(rows):
    assert len(rows) == len({(r['case'], r['file'], r['variant']) for r in rows}) == 54
    for variant in ['baseline', 'revision']:
        group = [r for r in rows if r['variant'] == variant]
        print(variant, 'median seconds', median(r['seconds'] for r in group))
        for name, cases, test in checks:
            sample = [r for r in group if r['case'] in cases]
            assert len(sample) == len(cases) * 3
            print(name, sum(test(r) for r in sample), '/', len(sample))


if __name__ == '__main__':
    report(json.loads(Path(__file__).with_name('responses.json').read_text()))
