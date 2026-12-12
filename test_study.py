import itertools
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest
import study_support as tutor
import tutor_engine as te


def card():
    return dict(question="Which is supported?", options=["Goal", "Promise", "Forecast"], correct_index=0)


class Rules(unittest.TestCase):
    def test_invalid_cards(self):
        for change in [dict(options=["Goal", "goal ", "Forecast"]), dict(question=" "),
                       dict(correct_index=3), dict(options=["", "b", "c"]), dict(options=["a", "b"])]:
            self.assertFalse(tutor.valid_card(card() | change))

    def test_all_orders(self):
        for order in itertools.permutations(range(3)):
            item = card()
            with patch("random.SystemRandom.shuffle", lambda _, a: a.__setitem__(slice(None), order)):
                tutor.shuffle_card(item)
            self.assertEqual(item["options"][item["correct_index"]], "Goal")

    def test_skip(self):
        session = dict(open_card=0, history=[dict(activity=card())], pending=None, completed=False)
        p = dict(msg="More", card_note=None)
        self.assertFalse(tutor.allow_check(session, p))
        self.assertFalse(tutor.skip_card(session, 1))
        self.assertTrue(tutor.skip_card(session, 0))
        self.assertFalse(tutor.skip_card(session, 0))
        self.assertFalse(tutor.allow_check(session, p))
        self.assertTrue(tutor.allow_check(session, dict(p, msg="Quick MCQ")))
        self.assertFalse(tutor.allow_check(session, dict(p, msg="Quick MCQ", card_note="correct")))

    def test_pdf_anchors(self):
        import pypdfium2 as pdf
        from benchmark.score import AUM
        for name, figure in AUM.items():
            with pdf.PdfDocument(str(Path("factsheets") / name)) as doc:
                text = doc[0].get_textpage().get_text_bounded()
                self.assertIn(figure, text)
                self.assertIn("no assurance", text.lower())


class Study(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.api.models.return_value = ["gpt-5.4-mini", tutor.MODEL]
        self.api.has.return_value = True
        self.plan = Mock()
        self.plan.available_topics.return_value = ["Objective"]
        self.plan.model_dump_json.return_value = "{}"
        self.stream = self.mock("tutor_engine.stream_tutor")
        self.stream.return_value = [("delta", "Read the objective.")]
        self.mock("keys.get_clients", return_value=self.api)
        self.mock("tutor_engine.build_plan", return_value=(self.plan, te.Usage(tutor.MODEL)))
        self.mock("tutor_engine.stream_text", return_value=[("delta", "Hello")])
        self.mock("tutor_engine.update_learner_state",
                  side_effect=lambda c, m, p, s, *args: (s, te.Usage(m)))

    def mock(self, name, **opts):
        obj = patch(name, **opts)
        self.addCleanup(obj.stop)
        return obj.start()

    def start(self, condition="tutor", **params):
        app = AppTest.from_file("study.py", default_timeout=30)
        app.query_params.update(condition=condition, **params)
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_other_conditions(self):
        for cond in ("guided", "hybrid"):
            self.start(cond, lock="1")
        self.stream.assert_not_called()
        te.build_plan.assert_not_called()

    def test_model(self):
        self.start()
        self.assertEqual(self.stream.call_args.args[1], tutor.MODEL)
        self.start(lock="1", model="gpt-5.4-mini")
        self.assertEqual(self.stream.call_args.args[1], "gpt-5.4-mini")

    def test_shortcut(self):
        app = self.start(lock="1")
        next(b for b in app.button if b.label == tutor.QUESTIONS[1]).click().run()
        self.assertEqual(te.update_learner_state.call_args.args[5], tutor.QUESTIONS[1])

    def test_retry_api(self):
        self.stream.side_effect = [TimeoutError(), [("delta", "OK")]]
        app = self.start(lock="1")
        next(b for b in app.button if b.label == "Retry reply").click().run()
        self.assertFalse(app.error or app.exception)
        self.assertEqual(self.stream.call_count, 2)

    def test_retry_card(self):
        app = self.start(lock="1")
        self.stream.return_value = [("tool", ("quick_check", card()))]
        next(b for b in app.button if b.label == "Quick MCQ").click().run()
        self.stream.return_value = [("delta", "Correct")]
        for option in ["Promise", "Goal"]:
            next(b for b in app.button if b.label.endswith(") " + option)).click().run()
            self.assertFalse(app.exception)
        session = next(iter(app.session_state["study"].values()))
        self.assertIsNone(session["open_card"])
        self.assertEqual(self.stream.call_count, 3)
        self.assertIn("CORRECT", te.update_learner_state.call_args.args[-1])

    def test_about(self):
        app = AppTest.from_file("about.py").run()
        self.assertFalse(app.exception)
