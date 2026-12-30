import unittest
from tma_noise import ROOTS, analyze


def fixture(cpus=(3,), n=6):
    return dict(format='topdown-run', version=1, run=dict(run_id='fixture', system_wide=False),
                samples=[dict(timestamp=t, cpu=c, metric_name=k, value=v, unit='% Slots')
                         for c in cpus for t in range(n)
                         for k,v in zip(ROOTS, (10,20,30,40) if c == 3 else (40,30,20,10))])


class Noise(unittest.TestCase):
    def test_separate_cpu(self):
        result = analyze(fixture((3,4)))
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(len(result['series']), 8)

    def test_zero_mad_spike(self):
        d = fixture()
        d['samples'][0]['value'] += 8
        d['samples'][1]['value'] -= 8
        report = analyze(d)
        self.assertEqual(report['status'], 'review')
        self.assertEqual(report['series'][0]['spikes'], [dict(timestamp=0, delta_pp=8)])

    def test_invalid(self):
        for mode in ('missing', 'duplicate', 'total', 'nan', 'empty', 'unit'):
            rows = (d := fixture())['samples']
            if mode == 'missing': rows.pop()
            if mode == 'duplicate': rows.append(rows[0])
            if mode == 'total': rows[0]['value'] += 3
            if mode == 'nan': rows[0]['value'] = float('nan')
            if mode == 'empty': rows.clear()
            if mode == 'unit': rows[0]['unit'] = 'ms'
            self.assertEqual(analyze(d)['status'], 'invalid', mode)
            self.assertFalse(analyze(d)['series'])

    def test_short(self):
        self.assertEqual(analyze(fixture(n=4))['status'], 'review')

    def test_marker_and_child(self):
        d = fixture()
        d['samples'][0]['status'] = '<'
        d['samples'].append(dict(timestamp=0, cpu=3, metric_name='Backend_Bound.Core_Bound', value=10))
        result = analyze(d)
        self.assertEqual(len(result['series']), 5)
        self.assertEqual(result['status'], 'review')
