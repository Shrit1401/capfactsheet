"""Matched Luna calls. The combined prompt must beat both alternatives at equal cache rates."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import random

from benchmark.protocol import GOLD, MODEL, SCRIPT
import tutor_engine as te

PROMPTS = ['tutor_friend', 'study_tutor', 'study_combined']


def sample(job):
    name, file, idx = job
    plan, pdf, planning = inputs[file]
    state = te.initial_state(plan.available_topics())
    history = []
    tracker = te.Usage(MODEL)
    if idx:
        prior = ('We can check the factsheet together.' if idx == 3 else
                 'An expense ratio describes ongoing costs. Direct has the lower printed rate here.')
        history = [dict(role='assistant', content=prior), dict(role='user', content=SCRIPT[idx])]
        state, tracker = te.update_learner_state(client, MODEL, plan, state, prior, SCRIPT[idx], None)
    inp = te.build_tutor_input(pdf, plan, history, state)
    reply, calls = '', []
    for kind, v in te.stream_tutor(client, MODEL, te.load_prompt(name), inp, te.tutor_tools(plan, True, True), 'low'):
        if kind == 'delta':
            reply += v
        elif kind == 'tool':
            calls.append(v)
        elif kind == 'done':
            usage = v
    assert usage.input_tokens and usage.output_tokens
    total = usage + tracker + planning
    return dict(prompt=name, file=file, turn=idx, reply=reply, calls=calls,
                tutor=usage.as_dict(), tracker=tracker.as_dict(), planner=planning.as_dict(),
                estimated=total.cost, uncached=te.Usage(MODEL, total.input_tokens, 0, total.output_tokens).cost)


if __name__ == '__main__':
    client = te.Clients(os.environ['OPENAI_API_KEY'])
    inputs = {}
    for file in GOLD:
        data = (Path('factsheets') / file).read_bytes()
        plan, planning = te.build_plan(client, MODEL, data, file)
        assert not planning.input_tokens, 'Run with warm lesson plans for all three arms'
        inputs[file] = plan, te.pdf_part(data, file), planning
    jobs = [(name, file, i) for name in PROMPTS for file in GOLD for i in (0, 3, 4)]
    random.Random(1401).shuffle(jobs)
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(sample, jobs))
    Path('benchmark/cost_sample.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    for name in PROMPTS:
        print(name, {k:sum(r[k] for r in rows if r['prompt']==name) for k in ['estimated','uncached']})
