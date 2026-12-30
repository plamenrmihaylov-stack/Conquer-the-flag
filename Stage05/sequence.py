"""Validate three checked Stage05 runs. Use --next daily or --quick for a same-day check."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import time

from validated import LEVELS, PROTOCOL, digest, summarize

MATCH = ('cpu', 'core', 'flags', 'compiler', 'source', 'header', 'binary')


def start(run):
    return datetime.strptime(run['start_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)


def evaluate(runs):
    if not 1 <= len(runs) <= 3:
        raise ValueError('expected one to three stages')
    summaries = []
    times = []
    reference = runs[0]
    for run in runs:
        if any(run[key] != reference[key] for key in MATCH):
            raise ValueError('machine, CPU affinity, compiler or build changed')
        protocol = run.get('protocol', 'legacy')
        if protocol != reference.get('protocol', 'legacy') or protocol not in ('legacy', PROTOCOL):
            raise ValueError('incompatible collection protocols')
        trials = run['trials']
        if protocol == PROTOCOL and any(type(t.get('cpu_ns')) is not int or t['cpu_ns'] <= 0
                                        for t in trials):
            raise ValueError('missing process CPU time')
        expected = [(n, i, n if i else 10_000_000) for n in LEVELS for i in range(4)]
        if [(t['level'], t['trial'], t['operations']) for t in trials] != expected:
            raise ValueError('missing, duplicate or out-of-order trials')
        if any(type(t['ns']) is not int or t['ns'] <= 0 or not math.isfinite(float(t['sum']))
               for t in trials):
            raise ValueError('invalid duration or sum')
        if [t['sum'] for t in trials] != [t['sum'] for t in reference['trials']]:
            raise ValueError('cross-stage sum mismatch')
        summary = summarize([t for t in trials if t['trial']])
        status = 'pass' if all(row['passed'] for row in summary) else 'fail'
        if run['status'] != status or run['summary'] != summary:
            raise ValueError('stored status or summary disagrees with raw trials')
        current = start(run)
        if times and current <= times[-1]:
            raise ValueError('stage timestamps must increase')
        times.append(current)
        summaries.append(summary)

    gaps = [(b-a).total_seconds() for a, b in zip(times, times[1:])]
    result = dict(stages=len(runs), gaps_seconds=gaps, status='incomplete',
                  scope='partial', failed_workloads_by_stage=[
                      [r['operations'] for r in group if not r['passed']] for group in summaries])
    if len(runs) < 3:
        return result
    result['scope'] = 'multi-day' if min(gaps) >= 86400 else 'short-interval'
    result['workloads'] = []
    for group in zip(*summaries):
        means = [row['mean_mops'] for row in group]
        cv = 100 * statistics.stdev(means) / statistics.mean(means)
        loss = max(100 * (means[0] - m) / means[0] for m in means[1:])
        result['workloads'].append(dict(operations=group[0]['operations'], means_mops=means,
            across_stage_cv_pct=cv, worst_loss_vs_first_pct=loss,
            passed=all(row['passed'] for row in group) and cv <= 5 and loss <= 20))
    result['status'] = 'pass' if all(row['passed'] for row in result['workloads']) else 'fail'
    return result


def markdown(result, runs):
    lines = ['# Stage05 validation', '',
             f"**{result['status'].upper()}** · {result['scope']} · {len(runs)}/3 stages", '',
             'Each stage cell shows mean million operations/s and sample CV. '
             'The final CV compares stage means. A negative loss indicates a gain.', '',
             '| Operations | Stage 1 | Stage 2 | Stage 3 | Across CV | Worst loss vs stage 1 | Result |',
             '|---|---:|---:|---:|---:|---:|---|']
    for i, n in enumerate(LEVELS):
        cells = [f'{n:,}']
        for run in runs:
            row = run['summary'][i]
            cells.append(f"{row['mean_mops']:.2f} / {row['cv_pct']:.2f}%" +
                         ('' if row['passed'] else ' FAIL'))
        cells.extend(['—'] * (3 - len(runs)))
        if 'workloads' in result:
            row = result['workloads'][i]
            cells.extend([f"{row['across_stage_cv_pct']:.2f}%",
                          f"{row['worst_loss_vs_first_pct']:+.2f}%",
                          'Pass' if row['passed'] else 'Fail'])
        else:
            cells.extend(['—', '—', 'Pending'])
        lines.append('| ' + ' | '.join(cells) + ' |')
    lines.append('')
    for i, run in enumerate(runs, 1):
        lines.append(f"- [Stage {i}](stage-{i}/results.json) · {run['start_utc']} · {run['status']}")
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ('quick', 'next', 'report'):
        mode.add_argument('--' + name, action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--ffc', type=Path)
    parser.add_argument('--cpu', type=int, default=3)
    args = parser.parse_args()
    folder = args.out
    if not args.report and not args.ffc:
        parser.error('--ffc is required to collect trials')
    if args.quick and folder.exists():
        parser.error('--quick requires a fresh output directory')
    runs = []
    for i in range(1, 4):
        path = folder / f'stage-{i}' / 'results.json'
        if path.parent.exists():
            if len(runs) != i - 1 or not path.is_file():
                parser.error('missing or interrupted stage, preserve evidence and start a new sequence')
            runs.append(json.loads(path.read_text()))
    if runs:
        result = evaluate(runs)
    elif args.report:
        parser.error('no results found')
    if args.next and runs:
        if len(runs) == 3:
            parser.error('sequence complete, use --report')
        if any(g < 86400 for g in result['gaps_seconds']) or (
                datetime.now(timezone.utc) - start(runs[-1])).total_seconds() < 86400:
            parser.error('daily validation requires at least 24 hours between stage starts')
        if runs[0].get('protocol', 'legacy') != PROTOCOL:
            parser.error('cannot resume a sequence with a different collection protocol')
        if args.cpu != runs[0]['core'] or digest(args.ffc / 'ffc.h') != runs[0]['header']:
            parser.error('CPU or header differs from the reference')
    for i in range(len(runs)+1, 4):
        if args.report:
            break
        if args.quick and i == 3:
            time.sleep(30)
        dest = folder / f'stage-{i}'
        proc = subprocess.run([sys.executable, str(Path(__file__).with_name('validated.py')),
                               '--cpu', str(args.cpu), '--ffc', str(args.ffc), '--out', str(dest)])
        if not (dest / 'results.json').is_file():
            parser.error('stage did not produce results')
        run = json.loads((dest / 'results.json').read_text())
        if proc.returncode and not (proc.returncode == 1 and run['status'] == 'fail'):
            parser.error('stage interrupted or invalid')
        runs.append(run)
        result = evaluate(runs)
        if args.next:
            break
    text = json.dumps(result, indent=2)
    (folder / 'sequence.json').write_text(text + '\n')
    (folder / 'summary.md').write_text(markdown(result, runs))
    print(text)
    if result['status'] == 'incomplete':
        return 2 if args.report else int(any(result['failed_workloads_by_stage']))
    return int(result['status'] != 'pass')


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f'Invalid sequence: {exc}')
