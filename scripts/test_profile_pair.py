import json
from pathlib import Path
from subprocess import CompletedProcess
import tempfile
import unittest
from unittest.mock import patch

import profile_pair as pair


class ProfileTests(unittest.TestCase):
    def test_symbols(self):
        result = pair.samples(['findmax_ffc(x)', 'ffc_compute_float', 'strtod',
                               'double findmax_fastfloat<char16_t>(x)',
                               'double findmax_fastfloat<char>(x)'])
        self.assertEqual(result['self_percent'], {'ffc': 40, 'fastfloat': 20})
        with self.assertRaises(ValueError):
            pair.samples(['[unknown]', 'findmax_ffc()'])

    def test_workflow(self):
        def fake(*cmd):
            events = 'cycles instructions branches branch-misses'.split()
            stderr = ''.join(f'100,,{e}:u,1,100\n' for e in events)
            stdout = 'findmax_ffc()\ndouble findmax_fastfloat<char>()\n'
            return CompletedProcess(cmd, 0, stdout, stderr)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, cand = root / 'base', root / 'cand'
            base.write_bytes(b'B')
            cand.write_bytes(b'C')
            for refused in (False, True):
                output = root / str(refused)
                argv = ['profile_pair', str(base), str(cand), '--out', str(output)]
                with patch('sys.argv', argv), patch.object(pair, 'run') as run, patch('builtins.print'):
                    run.side_effect = (lambda *c: CompletedProcess(c, 1, '', 'unsupported')) if refused else fake
                    self.assertEqual(pair.main(), 3 if refused else 0)
                report = json.loads((output / 'summary.json').read_text())
                self.assertEqual([r['variant'] for r in report['captures']],
                                 [] if refused else ['baseline', 'candidate'] * 3)


if __name__ == '__main__':
    unittest.main()
