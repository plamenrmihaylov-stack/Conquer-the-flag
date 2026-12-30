import tempfile
from pathlib import Path
import unittest
from pipeline_check import group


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
