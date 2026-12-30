import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import capture_tma as c


class Capture(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            error = SimpleNamespace(returncode=1, stderr='No supported events found.')
            with patch('capture_tma.subprocess.run', return_value=error):
                self.assertFalse(c.probe(4, Path(tmp)))
                self.assertEqual((Path(tmp)/'probe.txt').read_text(), error.stderr)

    def test_export(self):
        try:
            import topdown
        except ImportError:
            self.skipTest('integration requires topdown-profiler 0.3.3')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            a = SimpleNamespace(out=path, binary=path/'binary', reference=path/'ref',
                                group=None, cpu=4)
            a.binary.write_text('fixture')
            a.reference.write_text(json.dumps(dict(core=4, cpu='fixture', binary=c.digest(a.binary),
                source=c.digest(c.HERE/'validated.c'), flags=[], compiler='fixture', header='fixture',
                trials=[dict(level=10**9, sum=str(x)) for x in (1,2,2,2)])))
            def fake(cmd, **kwargs):
                self.assertEqual(cmd[cmd.index('-C')+1], '4')
                self.assertIn('taskset', cmd)
                (path/'affinity.txt').write_text('[4]')
                csv = ''.join(f'{t}.000,{metric},25,% Slots\n' for t in range(1,7) for metric in c.ROOTS)
                return SimpleNamespace(returncode=0, stdout='1 1 1\n'+'2 2 2\n'*3, stderr=csv)
            with patch('capture_tma.shutil.which', return_value=str(a.binary)), \
                    patch('capture_tma.subprocess.run', side_effect=fake):
                info = dict(cpu_model='fixture')
                self.assertEqual(c.capture(a,info),0)
                self.assertEqual(info['windows'],6)
                self.assertEqual(set(info['slot_medians_pct']),set(c.ROOTS))
                self.assertTrue(json.loads((path/'export.json').read_text())['run']['system_wide'])


if __name__ == '__main__':
    unittest.main()
