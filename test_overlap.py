import io
import unittest
from overlap import comparisons, write
from panel import ROOT, RULES, load_panel


class OverlapTests(unittest.TestCase):
    def test_release(self):
        output = io.StringIO()
        write(output)
        self.assertEqual(output.getvalue(), (ROOT / "overlap.csv").read_text())

    def test_pairs(self):
        panel = load_panel()
        results = list(comparisons(panel))
        self.assertEqual(len(results), 24)
        for r in results:
            idx = 2 * RULES.index(r["rule"]) + int(r["score"] == "executed")
            self.assertEqual(sum(r[k] for k in ("both","only_a","only_b","neither")), 1147)
            for side in "ab":
                self.assertEqual(r["both"] + r["only_" + side],
                                 sum(x.flags[idx] for x in panel[r[side]]))
            self.assertEqual(sum(v for k,v in r.items() if k.startswith("companies_")), 100)
            self.assertEqual(r["different"], r["only_a"] + r["only_b"])
            self.assertEqual(r["net_a"], r["only_a"] - r["only_b"])

    def test_misaligned_questions(self):
        panel = load_panel()
        next(iter(panel.values())).reverse()
        with self.assertRaises(ValueError):
            list(comparisons(panel))
