import unittest
from validated import LEVELS, parse_block, summarize


class Gate(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(operations=n, ns=n*25, sum=str(n)) for n in LEVELS for _ in range(3)]

    def test_block(self):
        rows = parse_block(LEVELS[0], '250 249 10\n25 23 1\n26 24 1\n24 23 1\n')
        self.assertEqual([r['operations'] for r in rows], [10_000_000] + [1_000_000]*3)
        self.assertEqual([r['trial'] for r in rows], list(range(4)))
        self.assertEqual(rows[1]['cpu_ns'], 23)
        self.assertEqual(rows[1]['ns'], 25)

    def test_invalid_block(self):
        for invalid in ('1 2 3\n', '1 0 3\n'*4, '1 2 nan\n'*4, '0 2 3\n'*4):
            with self.assertRaises(ValueError):
                parse_block(LEVELS[0], invalid)

    def test_steady(self):
        self.assertTrue(all(r['passed'] for r in summarize(self.rows)))

    def test_variability(self):
        self.rows[8]['ns'] *= 1.2
        medium = summarize(self.rows)[2]
        self.assertGreater(medium['cv_pct'], 5)
        self.assertLess(medium['loss_pct'], 20)
        self.assertFalse(medium['passed'])

    def test_degradation(self):
        for r in self.rows[-3:]:
            r['ns'] *= 2
        self.assertFalse(summarize(self.rows)[3]['passed'])

    def test_missing(self):
        with self.assertRaises(ValueError):
            summarize(self.rows[:-1])

    def test_sum(self):
        self.rows[1]['sum'] = '0'
        with self.assertRaises(ValueError):
            summarize(self.rows)


if __name__ == '__main__':
    unittest.main()
