"""Live end-to-end smoke tests. Requires OPENAI_API_KEY and Streamlit."""
import os
from pathlib import Path
from streamlit.testing.v1 import AppTest


def start(file):
    app = AppTest.from_file(str(Path("study.py").resolve()), default_timeout=180)
    app.session_state["openai_key"] = os.environ["OPENAI_API_KEY"]
    app.query_params.update(condition="tutor", fund=file, lock="1")
    app.run()
    return app, app.session_state["study"][f"tutor|{file}|researcher"]


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()
    assert not app.exception and not app.error, [e.value for e in app.error]


def exercise(file, outcome):
    app, s = start(file)
    assert not app.exception and not app.error, [e.value for e in app.error]
    click(app, "Quick MCQ")
    idx = s["open_card"]
    assert idx is not None, s["history"][-1]["content"]
    card = s["history"][idx]["activity"]
    print(file, outcome, card, flush=True)
    if outcome == "skip":
        click(app, "Skip this check")
        assert card["skipped"] and not card["attempts"]
    else:
        right = card["correct_index"]
        wrong = [i for i in range(3) if i != right]
        for i in ([right] if outcome == "correct" else wrong):
            app.button(key=f"card-tutor|{file}|researcher-{idx}-{i}").click().run()
            assert not app.exception and not app.error, [e.value for e in app.error]
            print(s["history"][-1]["content"], flush=True)
            assert card["closed"] == (i == right or len(card["attempts"]) == 2)
    assert s["open_card"] is None
    print("PASS", file, outcome, flush=True)


if __name__ == "__main__":
    for path, outcome in zip(sorted(Path("factsheets").glob("*.pdf")), ["retry", "correct", "skip"]):
        exercise(path.name, outcome)
