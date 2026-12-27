"""Reproduce the paired FinQA score comparison using only Python 3.9+."""

import csv
import random
from collections import defaultdict

from panel import load_panel


def interval(pairs, tail):
    groups = defaultdict(list)
    for company, stated, executed in pairs:
        groups[company].append(executed - stated)
    units = [(sum(values), len(values)) for _, values in sorted(groups.items())]
    rng = random.Random(20261130)
    draws = []
    for _ in range(10000):
        sample = rng.choices(units, k=len(units))
        draws.append(100 * sum(d for d, n in sample) / sum(n for d, n in sample))
    draws.sort()

    def percentile(p):
        pos = (len(draws) - 1) * p
        i = int(pos)
        return draws[i] + (pos - i) * (draws[i + 1] - draws[i])

    return percentile(tail), percentile(1 - tail)


def compare():
    for model, rows in sorted(load_panel().items()):
        for rule, tail in [("primary", 0.003125), ("relaxed", 0.025)]:
            pairs = [(r.company, *r.scores(rule)) for r in rows]
            stated = sum(a for _, a, b in pairs)
            executed = sum(b for _, a, b in pairs)
            wins = sum(b > a for _, a, b in pairs)
            losses = sum(b < a for _, a, b in pairs)
            assert wins - losses == executed - stated
            low, high = interval(pairs, tail)
            yield [
                model,
                rule,
                stated,
                executed,
                wins,
                losses,
                f"{100 * (wins - losses) / len(pairs):+.2f}",
                f"{low:+.2f}",
                f"{high:+.2f}",
            ]


if __name__ == "__main__":
    import sys

    writer = csv.writer(sys.stdout)
    writer.writerow(
        [
            "model",
            "rule",
            "stated",
            "executed",
            "wins",
            "losses",
            "change_pp",
            "low_pp",
            "high_pp",
        ]
    )
    writer.writerows(compare())
