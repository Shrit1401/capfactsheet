import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pypdfium2 as pdf
from streamlit.testing.v1 import AppTest

from benchmark.audit import DATA, compare, load, verify
from benchmark.protocol import GOLD, REPEATS, RUBRIC, SCRIPT


class Benchmark(unittest.TestCase):
    def test_references(self):
        for file, (average, direct, regular) in GOLD.items():
            with pdf.PdfDocument(str(Path("factsheets") / file)) as doc:
                text = doc[0].get_textpage().get_text_bounded()
                for token in (average, direct + "%", regular + "%"):
                    self.assertIn(token, text)

    def test_reject_missing(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "manifest.json").write_bytes((DATA / "manifest.json").read_bytes())
            with self.assertRaisesRegex(ValueError, "Missing"):
                verify(path)

    def test_pair_orientation(self):
        rows = {}
        for repeat, (old, new) in enumerate([(True, True), (True, False), (False, True), (False, True)]):
            for arm, result in zip(["original", "revised"], [old, new]):
                rows[len(rows)] = dict(file="a", repeat=repeat, arm=arm,
                                       failures={} if result else {"quiz": "no card"})
        self.assertEqual(compare(rows, "quiz"), [2, 3, 2, 1, 1])

    def test_review(self):
        rows = load()
        self.assertEqual(len(rows), len(GOLD)*REPEATS*2)
        for name in RUBRIC:
            a, b, wins, ties, losses = compare(rows, name)
            self.assertEqual(wins + ties + losses, len(rows)//2)
            self.assertEqual(b - a, wins - losses)
        for row in rows.values():
            self.assertTrue(len(row["turns"]) == len(SCRIPT) or "error" in row)

    def test_app(self):
        with patch.dict("os.environ", OPENAI_API_KEY="local-test"), patch(
                "tutor_engine.stream_tutor", return_value=[("delta", "test")]) as model:
            app = AppTest.from_file("app.py", default_timeout=20)
            app.query_params["condition"] = "tutor"
            app.run()
            self.assertFalse(app.exception or app.error)
            self.assertEqual(model.call_args.args[1], "gpt-6-luna")
            self.assertFalse(any(f.value for f in app.text_input))
            app.switch_page("benchmark_page.py").run()
            self.assertFalse(app.exception or app.error)
            self.assertEqual(app.metric[0].value, "9")
            app.selectbox[0].select(list(GOLD)[2]).run()
            app.checkbox[0].check().run()
            self.assertEqual(app.metric[0].value, "3")
            self.assertFalse(app.exception or app.error)
            self.assertEqual(model.call_count, 1)

    def test_blind_review(self):
        app = AppTest.from_file("benchmark_page.py", default_timeout=20)
        app.query_params["blind"] = "1"
        app.run()
        self.assertFalse(app.exception or app.error)
        self.assertEqual(len(app.metric), 0)
        self.assertEqual(len(app.radio), 5)
        app.radio[0].set_value("Pass").run()
        app.selectbox[0].select(2).run()
        self.assertIsNone(app.radio[0].value)
        app.selectbox[0].select(1).run()
        self.assertEqual(app.radio[0].value, "Pass")
        self.assertEqual(len(app.session_state["independent_ratings"]), 1)
