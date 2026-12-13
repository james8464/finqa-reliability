"""Re-score the same-response pairs in additional.csv with decimal arithmetic."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


def compare(path=Path(__file__).with_name('additional.csv')):
    samples = defaultdict(dict)
    with path.open() as source:
        for row in csv.DictReader(source):
            group = samples[row['sample'], row['model']]
            case = row['case']
            if case in group:
                raise ValueError('Duplicate case')
            group[case] = tuple(Decimal(row[k]) if row[k] else None
                                for k in ('reference', 'stated', 'executed'))
    for (sample, model), group in sorted(samples.items()):
        for threshold in ('0.00005', '0.0005'):
            def hit(answer, gold):
                return answer is not None and abs(answer-gold) <= Decimal(threshold)
            pairs = [(hit(a,gold), hit(b,gold)) for gold,a,b in group.values()]
            yield (sample, model, threshold, len(pairs), sum(a for a,b in pairs),
                   sum(b for a,b in pairs), sum(b>a for a,b in pairs), sum(a>b for a,b in pairs))


if __name__ == '__main__':
    print('Sample,Model,Tolerance,Questions,Stated,Executed,Fixed,New errors')
    for result in compare():
        print(*result, sep=',')
