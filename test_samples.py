import unittest
from compare_samples import compare


class SampleChecks(unittest.TestCase):
    def test_paired_counts(self):
        rows = list(compare())
        self.assertEqual(len(rows), 16)
        for sample, model, threshold, n, stated, executed, fixed, lost in rows:
            self.assertEqual(executed-stated, fixed-lost)
            if sample == 'synthetic':
                self.assertEqual((n, stated, executed), (3, 3, 3))
            elif model == 'glm-5.3-flash':
                self.assertEqual((n, stated, executed), (12, 8 if threshold == '0.00005' else 10, 12))
            else:
                self.assertEqual((n, stated, executed), (12, 10, 10))
