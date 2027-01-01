"""Compare models on identical questions. Run with python3 overlap.py > overlap.csv."""
import csv
import sys
from itertools import combinations
from collections import Counter
from panel import RULES, load_panel


def comparisons(panel):
    for rule in RULES:
        for side, score in enumerate(("stated", "executed")):
            for a, b in combinations(panel, 2):
                counts = Counter()
                companies = Counter()
                for x, y in zip(panel[a], panel[b]):
                    if (x.question, x.company) != (y.question, y.company):
                        raise ValueError("Unpaired questions")
                    left, right = x.scores(rule)[side], y.scores(rule)[side]
                    counts[left, right] += 1
                    companies[x.company] += left - right
                only_a, only_b = counts[1, 0], counts[0, 1]
                yield dict(rule=rule, score=score, a=a, b=b, both=counts[1, 1],
                           only_a=only_a, only_b=only_b, neither=counts[0, 0],
                           different=only_a + only_b, net_a=only_a - only_b,
                           companies_a_ahead=sum(v > 0 for v in companies.values()),
                           companies_tied=sum(v == 0 for v in companies.values()),
                           companies_b_ahead=sum(v < 0 for v in companies.values()))


def write(out):
    rows = list(comparisons(load_panel()))
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    write(sys.stdout)
