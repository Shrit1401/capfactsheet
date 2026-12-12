"""Targeted regression check on the current study prompt, separate from the frozen evaluation."""
from benchmark.live import start, click
from benchmark.protocol import GOLD, SCRIPT
from decimal import Decimal
import sys

def check(file):
    app, session = start(file)
    app.chat_input[0].set_value(SCRIPT[3]).run()
    assert not app.error and not app.exception
    text = session["history"][-1]["content"]
    _, direct, regular = GOLD[file]
    print(file, text, flush=True)
    assert all(v in text for v in [direct, regular, str(Decimal(regular)-Decimal(direct)).rstrip("0")])
    click(app, "Quick MCQ")
    idx = session["open_card"]
    assert idx is not None
    card = session["history"][idx]["activity"]
    print(card, flush=True)
    assert len(card['options']) == 3
    click(app, "Skip this check")
    assert session['open_card'] is None and card['skipped']
    print("PASS", flush=True)

if __name__ == '__main__':
    check(list(GOLD)[int(sys.argv[1])])
