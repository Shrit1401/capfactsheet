"""Condition 3 interaction rules, independent of Streamlit."""

MODEL = "gpt-6-luna"
QUESTIONS = (
    "Is my money's growth guaranteed?",
    "How do I know if this fund did well?",
)
ACTIONS = {
    "Explain simply": "Explain this more simply. Just an explanation, no follow-up question or quiz.",
    "Quick MCQ": "Give me a quick MCQ about what you just explained.",
}


def valid_card(card):
    options = card["options"]
    return (bool(card["question"].strip()) and len(options) == 3
            and all(o.strip() for o in options)
            and len({o.strip().casefold() for o in options}) == 3
            and 0 <= card["correct_index"] < 3)


def skip_card(session, idx):
    if session["open_card"] != idx or session["pending"] or session["completed"]:
        return False
    session["history"][idx]["activity"].update(closed=True, skipped=True)
    session["open_card"] = None
    return True


def shuffle_card(card):
    """Shuffle once on receipt so every rerender and the tracker see the same key."""
    from random import SystemRandom
    order = list(range(3))
    SystemRandom().shuffle(order)
    card["options"] = [card["options"][i] for i in order]
    card["correct_index"] = order.index(card["correct_index"])


def allow_check(session, pending):
    if session["open_card"] is not None or pending["card_note"]:
        return False
    skipped = any((h.get("activity") or {}).get("skipped") for h in session["history"])
    if not skipped:
        return True
    import re
    return bool(re.search(r"\b(quiz|mcq|quick check|test me)\b", pending["msg"] or "", re.I))
