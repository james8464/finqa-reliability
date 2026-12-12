"""Integrity checks for the public FinQA extract."""
import csv
import unittest
from collections import Counter
from pathlib import Path

from analyse import compare

ROOT = Path(__file__).parent


class ResultsTest(unittest.TestCase):
    def test_matched_panel(self):
        companies = {}
        pairs = Counter()
        with (ROOT / "outcomes.csv").open(newline="") as source:
            for row in csv.DictReader(source):
                q = row["question"]
                pairs[row["model"], q] += 1
                self.assertEqual(companies.setdefault(q, row["company"]), row["company"])
                for key in ("stated", "executed"):
                    flags = row[key], row[key + "_relaxed"]
                    self.assertIn(flags, {("0", "0"), ("0", "1"), ("1", "1")})
        self.assertEqual(len(set(companies.values())), 100)
        self.assertEqual(len(companies), 1147)
        self.assertEqual(len(pairs), 4588)
        self.assertEqual(set(pairs.values()), {1})

    def test_reproduce_summary(self):
        with (ROOT / "summary.csv").open(newline="") as source:
            expected = list(csv.reader(source))[1:]
        self.assertEqual([list(map(str, row)) for row in compare()], expected)


if __name__ == "__main__":
    unittest.main()
