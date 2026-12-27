"""Checks on paired outcomes, company weights and the published explorer."""

import io
import tempfile
import unittest
from pathlib import Path

from panel import MODELS, ROOT, Pair, load_panel
from sensitivity import (
    by_company,
    sensitivity,
    transitions,
    web_data,
    write_csv,
    write_js,
)


class SensitivityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = load_panel()

    def test_weighting_and_omissions(self):
        rows = [
            Pair(1, 1, (0, 1, 1, 1)),
            Pair(2, 2, (1, 0, 1, 0)),
            Pair(3, 2, (1, 1, 1, 1)),
            Pair(4, 2, (0, 0, 0, 0)),
        ]
        result = sensitivity(list(by_company(rows, "primary")))
        self.assertEqual(result["question_pp"], 0)
        self.assertAlmostEqual(result["equal_company_pp"], 100 / 3)
        self.assertAlmostEqual(result["omit_min_pp"], -100 / 3)
        self.assertEqual(result["omit_max_pp"], 100)
        with self.assertRaisesRegex(ValueError, "two companies"):
            list(by_company(rows[:1], "primary"))

    def test_transitions_reproduce_both_rules(self):
        for rows in self.panel.values():
            counts = list(transitions(rows))
            self.assertEqual(len(counts), 16)
            self.assertEqual(sum(c["questions"] for c in counts), 1147)
            for rule in ("primary", "relaxed"):
                fixes = sum(c["questions"] for c in counts if c[rule] == "fixed")
                losses = sum(c["questions"] for c in counts if c[rule] == "lost")
                self.assertEqual(
                    fixes - losses,
                    sum(b - a for a, b in (r.scores(rule) for r in rows)),
                )

    def test_glm_new_fix_and_hy4_company(self):
        glm = self.panel["glm-5.3-flash"]
        changes = {
            (t["primary"], t["relaxed"]): t["questions"] for t in transitions(glm)
        }
        self.assertEqual(changes["fixed", "both"], 82)
        self.assertEqual(changes["fixed", "fixed"], 38)
        self.assertEqual(
            [
                r.question
                for r in glm
                if r.outcome("primary") == "neither" and r.outcome("relaxed") == "fixed"
            ],
            [514],
        )
        groups = by_company(self.panel["hy4-flash-free"], "primary")
        company = next(c for c in groups if c["company"] == 48)
        self.assertEqual(
            (company["questions"], company["lost"], company["without_pp"]), (65, 10, 0)
        )

    def test_explorer_flags(self):
        data = web_data(self.panel)
        self.assertEqual(len(data["rows"]), 1147)
        for q, c, *scores in data["rows"]:
            self.assertEqual(len(scores), len(MODELS))
            for model, flags in zip(MODELS, scores):
                self.assertEqual(
                    self.panel[model][q - 1], Pair(q, c, tuple(map(int, flags)))
                )

    def test_published_files(self):
        csv = io.StringIO()
        write_csv(self.panel, "summary", csv)
        self.assertEqual(csv.getvalue(), (ROOT / "sensitivity.csv").read_text())
        js = io.StringIO()
        write_js(self.panel, js)
        self.assertEqual(js.getvalue(), (ROOT / "panel-data.js").read_text())

    def test_bad_input_fails_before_analysis(self):
        header, row = (ROOT / "outcomes.csv").read_text().splitlines()[:2]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.csv"
            for error, rows in [
                ("duplicate", [row, row]),
                ("inconsistent company", [row, "glm-5.3-flash,1,2,1,1,1,1"]),
                ("removed a pass", ["glm-5.3-flash,1,1,1,0,0,1"]),
                ("binary flags", ["glm-5.3-flash,1,1,1,0,1,2"]),
                ("expected all", [row]),
            ]:
                with (
                    self.subTest(error=error),
                    self.assertRaisesRegex(ValueError, error),
                ):
                    path.write_text("\n".join([header, *rows]))
                    load_panel(path)


if __name__ == "__main__":
    unittest.main()
