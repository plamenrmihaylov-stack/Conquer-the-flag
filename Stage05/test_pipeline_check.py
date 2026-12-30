import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from pipeline_check import group, main


class Membership(unittest.TestCase):
    def test_hybrid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for kind, cores in [('core','0-3,6'),('atom','4-5,7')]:
                (root/('cpu_'+kind)).mkdir()
                (root/('cpu_'+kind)/'cpus').write_text(cores)
            self.assertEqual(group(3,root),['--group','core'])
            self.assertEqual(group(4,root),['--group','atom'])
            with self.assertRaises(ValueError):
                group(8,root)
            (root/'cpu_atom/cpus').write_text('3-5')
            with self.assertRaises(ValueError):
                group(3,root)


class Aggregation(unittest.TestCase):
    def test_exit_code_priority(self):
        for first in (0, 1, 2, 3):
            for second in (0, 1, 2, 3):
                with self.subTest(first=first, second=second), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    codes = (first, second)
                    expected = next((code for code in (2, 3, 1) if code in codes), 0)
                    reports = [(dict(status=str(code)), code) for code in codes]
                    with patch('pipeline_check.RESULTS', root), patch.object(Path, 'home', return_value=root), \
                            patch('pipeline_check.check', side_effect=reports), patch('builtins.print'):
                        self.assertEqual(main(), expected)
                    summary = json.loads((root/'.local/state/ffc-pipeline/latest.json').read_text())
                    self.assertEqual(summary['exit_code'], expected)
                    self.assertEqual(summary['cpus'], {'3': reports[0][0], '4': reports[1][0]})
