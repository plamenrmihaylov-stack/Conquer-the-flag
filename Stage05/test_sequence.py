import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sequence import evaluate, main
from validated import LEVELS, PROTOCOL, summarize


def stage(day, duration=25, jitter=0):
    trials = []
    for n in LEVELS:
        for i in range(4):
            ops = n if i else 10_000_000
            trials.append(dict(level=n, operations=ops, trial=i, sum=str(ops),
                               ns=ops * (duration + (jitter if i == 1 else 0))))
    summary = summarize([r for r in trials if r['trial']])
    status = 'pass' if all(r['passed'] for r in summary) else 'fail'
    return dict(cpu='fixture', core=3, compiler='gcc', flags=[], source='a', header='b',
                binary='c', trials=trials, summary=summary, status=status,
                start_utc=f'2026-12-{day:02d}T12:00:00Z')


class Sequence(unittest.TestCase):
    def test_protocol_and_cpu_time(self):
        runs = [stage(i) for i in (1, 2, 3)]
        runs[1]['protocol'] = 'same-process-v2'
        with self.assertRaisesRegex(ValueError, 'protocol'):
            evaluate(runs)
        for run in runs:
            run['protocol'] = 'same-process-v2'
        with self.assertRaisesRegex(ValueError, 'CPU time'):
            evaluate(runs)
        for run in runs:
            for trial in run['trials']:
                trial['cpu_ns'] = trial['ns'] // 2
        self.assertEqual(evaluate(runs)['workloads'][0]['means_mops'], [40]*3)

    def test_daily(self):
        report = evaluate([stage(i) for i in (1, 2, 3)])
        self.assertEqual((report['scope'], report['status']), ('multi-day', 'pass'))

    def test_incomplete(self):
        self.assertEqual(evaluate([stage(1), stage(2)])['status'], 'incomplete')

    def test_between_stage_variation(self):
        runs = [stage(1), stage(2, 30), stage(3)]
        self.assertTrue(all(r['status'] == 'pass' for r in runs))
        self.assertEqual(evaluate(runs)['status'], 'fail')

    def test_one_bad_stage(self):
        self.assertEqual(evaluate([stage(1), stage(2, jitter=3), stage(3)])['status'], 'fail')

    def test_corrupt(self):
        for key, bad in [('binary', 'different'), ('core', 1), ('trials', []),
                         ('start_utc', stage(1)['start_utc']), ('summary', [])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                evaluate([stage(1), {**stage(2), key: bad}, stage(3)])

    def test_sum_mismatch(self):
        r = stage(2)
        for t in r['trials']:
            t['sum'] = '9'
        with self.assertRaises(ValueError):
            evaluate([stage(1), r])

    def test_quick(self):
        def fake(cmd):
            dest = Path(cmd[-1])
            dest.mkdir(parents=True)
            data = stage(1)
            data['start_utc'] = '2026-12-01T12:00:0' + dest.name[-1] + 'Z'
            (dest/'results.json').write_text(json.dumps(data))
            return type('Result', (), {'returncode': 0})

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/'check'
            with patch('sequence.subprocess.run', side_effect=fake), patch('builtins.print'), \
                    patch('sequence.time.sleep') as sleep, patch('sys.argv', [
                        'sequence.py', '--quick', '--out', str(folder), '--ffc', 'ffc']):
                self.assertEqual(main(), 0)
                sleep.assert_called_once_with(30)
            self.assertEqual(json.loads((folder/'sequence.json').read_text())['scope'], 'short-interval')

    def test_too_early(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'stage-1'
            path.mkdir()
            (path/'results.json').write_text(json.dumps(stage(1)))
            with patch('sequence.datetime') as dt, patch('sys.stderr'), patch('sys.argv', [
                    'sequence.py', '--next', '--out', tmp, '--ffc', 'ffc']):
                from datetime import datetime, timezone
                dt.strptime = datetime.strptime
                dt.now.return_value = datetime(2026, 12, 2, 11, 59, tzinfo=timezone.utc)
                with self.assertRaises(SystemExit) as exc:
                    main()
                self.assertEqual(exc.exception.code, 2)
                self.assertFalse((Path(tmp)/'stage-2').exists())

    def test_next_rejects_legacy_before_running(self):
        for protocol in (None, 'legacy'):
            with self.subTest(protocol=protocol), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp)/'stage-1'
                path.mkdir()
                run = stage(1)
                if protocol is not None:
                    run['protocol'] = protocol
                (path/'results.json').write_text(json.dumps(run))
                with patch('sequence.datetime') as dt, patch('sequence.subprocess.run') as execute, \
                        patch('sequence.digest', return_value='b'), patch('sys.stderr') as stderr, \
                        patch('sys.argv', ['sequence.py', '--next', '--out', tmp, '--ffc', 'ffc']):
                    from datetime import datetime, timezone
                    dt.strptime = datetime.strptime
                    dt.now.return_value = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
                    with self.assertRaises(SystemExit) as exc:
                        main()
                    self.assertEqual(exc.exception.code, 2)
                    self.assertIn('different collection protocol', ''.join(
                        call.args[0] for call in stderr.write.call_args_list))
                    execute.assert_not_called()
                self.assertFalse((Path(tmp)/'stage-2').exists())
                with patch('builtins.print'), patch('sys.argv', [
                        'sequence.py', '--report', '--out', tmp]):
                    self.assertEqual(main(), 2)

    def test_next_accepts_current_protocol(self):
        def current_stage(day):
            run = stage(day)
            run['protocol'] = PROTOCOL
            for trial in run['trials']:
                trial['cpu_ns'] = trial['ns'] // 2
            return run

        def fake(cmd):
            dest = Path(cmd[-1])
            dest.mkdir()
            (dest/'results.json').write_text(json.dumps(current_stage(2)))
            return type('Result', (), {'returncode': 0})

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'stage-1'
            path.mkdir()
            (path/'results.json').write_text(json.dumps(current_stage(1)))
            with patch('sequence.datetime') as dt, patch('sequence.digest', return_value='b'), \
                    patch('sequence.subprocess.run', side_effect=fake) as execute, patch('builtins.print'), \
                    patch('sys.argv', ['sequence.py', '--next', '--out', tmp, '--ffc', 'ffc']):
                from datetime import datetime, timezone
                dt.strptime = datetime.strptime
                dt.now.return_value = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
                self.assertEqual(main(), 0)
                execute.assert_called_once()
            self.assertEqual(json.loads((Path(tmp)/'sequence.json').read_text())['stages'], 2)


if __name__ == '__main__':
    unittest.main()
