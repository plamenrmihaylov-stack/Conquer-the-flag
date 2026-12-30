from datetime import datetime, timezone
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import daily
from test_sequence import stage


class Schedule(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.header = self.folder/'ffc.h'

    def add(self, day):
        data = stage(day)
        data['protocol'] = daily.PROTOCOL
        for row in data['trials']:
            row['cpu_ns'] = row['ns']
        folder = self.folder/f'stage-{day}'
        folder.mkdir()
        (folder/'results.json').write_text(json.dumps(data))

    def test_spacing(self):
        self.add(1)
        with patch('daily.now', return_value=datetime(2026,12,2,11,59,tzinfo=timezone.utc)):
            self.assertEqual(daily.inspect(self.folder, 3, self.header), 'waiting')
        with patch('daily.now', return_value=datetime(2026,12,2,12,tzinfo=timezone.utc)):
            with patch('daily.digest', side_effect=['b', 'a']):
                self.assertEqual(daily.inspect(self.folder, 3, self.header), 'due')
            with patch('daily.digest', return_value='changed'):
                with self.assertRaises(ValueError):
                    daily.inspect(self.folder, 3, self.header)

    def test_busy_sibling(self):
        with patch('daily.quiet_window', return_value={2: 3, 3: 0}), patch('daily.subprocess.run') as run:
            self.assertEqual(daily.advance(self.folder, 3, self.folder), 'deferred')
            run.assert_not_called()
            self.assertFalse((self.folder/'stage-1').exists())

    def test_no_extra_run(self):
        for day in range(1,4):
            self.add(day)
        with patch('daily.subprocess.run') as run:
            self.assertEqual(daily.advance(self.folder, 3, self.folder), 'pass')
            run.assert_not_called()

    def test_partial_evidence(self):
        (self.folder/'stage-1').mkdir()
        with self.assertRaises(FileNotFoundError):
            daily.inspect(self.folder, 3, self.header)


if __name__ == '__main__':
    unittest.main()
