"""Run once per new output directory. Store every turn, including failures."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import random
import time

from benchmark.protocol import GOLD, MODEL, REPEATS, SCRIPT, SEED
import tutor_engine as te


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(job):
    arm, file, repeat = job
    path = dest / f'{arm}-{file}-{repeat}.json'
    plan, pdf = inputs[file]
    state = te.initial_state(plan.available_topics())
    history = []
    record = dict(arm=arm, file=file, repeat=repeat, turns=[])
    for msg in SCRIPT:
        start = time.monotonic()
        try:
            if msg:
                last = history[-1]
                state, _ = te.update_learner_state(client, MODEL, plan, state,
                    last['content'] + te.describe_activity(last.get('activity')), msg, None)
                history.append(dict(role='user', content=msg))
            inp = te.build_tutor_input(pdf, plan, history, state)
            tools = [] if state.last_reply_type == 'wants_to_end' else te.tutor_tools(plan, True, True)
            text, calls = '', []
            for kind, value in te.stream_tutor(client, MODEL, prompts[arm], inp, tools, 'low'):
                if kind == 'delta':
                    text += value
                elif kind == 'tool':
                    calls.append(value)
            activity = te.tool_to_activity(*calls[0], plan) if calls else None
            history.append(dict(role='assistant', content=text, activity=activity))
            record['turns'].append(dict(text=text, calls=calls, seconds=round(time.monotonic()-start, 2)))
        except Exception as exc:
            record['error'] = type(exc).__name__
        path.write_text(json.dumps(record, indent=2, ensure_ascii=False))
        if 'error' in record:
            break
    print('completed', len(record['turns']), record.get('error',''), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    dest = parser.parse_args().directory
    dest.mkdir(parents=True, exist_ok=False)
    client = te.Clients(os.environ['OPENAI_API_KEY'])
    paths = {'original': Path('prompts/tutor_friend.md'), 'revised': Path('prompts/study_tutor.md')}
    prompts = {k: p.read_text() for k, p in paths.items()}
    files = [*paths.values(), Path('benchmark/protocol.py'), Path(__file__), Path('tutor_engine.py'),
             Path('prompts/tracker.md'), Path('prompts/planner.md'), *[Path('factsheets') / f for f in GOLD]]
    inputs = {}
    for file in GOLD:
        data = (Path('factsheets') / file).read_bytes()
        plan, _ = te.build_plan(client, MODEL, data, file)
        inputs[file] = plan, te.pdf_part(data, file)
    jobs = [(arm, f, n) for f in GOLD for n in range(1, REPEATS+1) for arm in paths]
    random.Random(SEED).shuffle(jobs)
    (dest / 'manifest.json').write_text(json.dumps(dict(model=MODEL, jobs=jobs,
        hashes={str(p.resolve().relative_to(Path.cwd())): digest(p) for p in files}), indent=2))
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(run, jobs))
