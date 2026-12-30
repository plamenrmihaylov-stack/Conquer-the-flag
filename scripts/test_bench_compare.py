import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('bench-compare.py')


class GateTest(unittest.TestCase):
    def check_gate(self, gain=2, noise=0, control=-1, identical=False, runs=3):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [sys.executable, str(SCRIPT), '--parser', 'ffc', '--dataset', 'random']
            for group in ('aa', 'baseline', 'candidate'):
                cmd.append('--' + group)
                for i in range(runs):
                    path = Path(tmp) / f'{group}{i}'
                    candidate = group == 'candidate'
                    sha = ('b' if candidate and not identical else 'a') * 16
                    value = 100 + (gain if candidate else 0)
                    if group == 'aa' and i == 2:
                        value += noise
                    if candidate and i == 2:
                        value += 30
                    stamp = i if group == 'aa' else 10 + 2 * i + int(candidate)
                    path.write_text(
                        f'# benchmark 20261228-{stamp:06d}\n# host: local\n# compiler: gcc\n'
                        f'# binary: test sha256: {sha}  tag: test  pinned: 3\n'
                        f'===== random [0,1] =====\nffc: {value} MB/s\nfastfloat: 100 MB/s\n'
                        'fastfloat: 50 MB/s\n===== canada.txt =====\nffc: 100 MB/s\n'
                        f'fastfloat: {100 + (control if candidate else 0)} MB/s\n'
                        '===== mesh.txt =====\nffc: 100 MB/s\nfastfloat: 100 MB/s\n')
                    cmd.append(str(path))
            return subprocess.run(cmd, text=True, capture_output=True)

    def test_exact_limits_and_large_candidate_spread(self):
        result = self.check_gate()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_rejections(self):
        for args, reason in [
            (dict(gain=1.99), 'must gain'),
            (dict(noise=2), 'must gain'),
            (dict(control=-1.01), 'regression'),
            (dict(identical=True), 'identical'),
            (dict(runs=2), 'at least three'),
        ]:
            with self.subTest(args=args):
                result = self.check_gate(**args)
                self.assertEqual(result.returncode, 1)
                self.assertIn(reason, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
