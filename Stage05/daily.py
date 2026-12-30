"""Advance due Stage05 sequences serially. Run periodically as the current user."""
import argparse
from datetime import datetime, timezone, timedelta
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time

from sequence import evaluate, start
from validated import PROTOCOL, digest

HERE = Path(__file__).resolve().parent


def now():
    return datetime.now(timezone.utc)


def activity(core):
    topology = Path(f'/sys/devices/system/cpu/cpu{core}/topology/thread_siblings_list')
    siblings = set()
    for group in topology.read_text().strip().split(','):
        bounds = group.split('-')
        siblings.update(range(int(bounds[0]), int(bounds[-1])+1))
    snapshot = {}
    for line in Path('/proc/stat').read_text().splitlines():
        label, *ticks = line.split()
        if label.startswith('cpu') and label[3:].isdigit() and int(label[3:]) in siblings:
            fields = list(map(int, ticks[:8]))
            snapshot[int(label[3:])] = (sum(fields)-fields[3]-fields[4], sum(fields))
    if set(snapshot) != siblings or core not in siblings:
        raise ValueError('missing CPU statistics')
    return snapshot


def quiet_window(core):
    before = activity(core)
    time.sleep(10)
    after = activity(core)
    return {c: 100*(after[c][0]-busy)/(after[c][1]-total)
            for c, (busy, total) in before.items()}


def inspect(folder, core, header):
    runs = []
    for i in (1, 2, 3):
        dest = folder / f'stage-{i}'
        if dest.exists():
            if i != len(runs)+1:
                raise ValueError('stage gap')
            runs.append(json.loads((dest/'results.json').read_text()))
    if not runs:
        return 'due'
    result = evaluate(runs)
    if runs[0]['core'] != core or any(g < 86400 for g in result['gaps_seconds']):
        raise ValueError('wrong core or short-interval results')
    if len(runs) == 3:
        return result['status']
    if now() < start(runs[-1]) + timedelta(days=1):
        return 'waiting'
    if (runs[0].get('protocol') != PROTOCOL or runs[0]['header'] != digest(header)
            or runs[0]['source'] != digest(HERE/'validated.c')):
        raise ValueError('build inputs changed')
    return 'due'


def advance(folder, core, ffc):
    status = inspect(folder, core, ffc/'ffc.h')
    if status != 'due':
        return status
    folder.mkdir(parents=True, exist_ok=True)
    busy = quiet_window(core)
    ready = all(0 <= v <= 2 for v in busy.values())
    with (folder/'preflight.jsonl').open('a') as log:
        print(json.dumps(dict(utc=now().isoformat(), busy_pct=busy, ready=ready)), file=log)
    if not ready:
        return 'deferred'
    cmd = [sys.executable, '-B', str(HERE/'sequence.py'), '--next', '--cpu', str(core),
           '--ffc', str(ffc), '--out', str(folder)]
    result = subprocess.run(cmd)
    state = inspect(folder, core, ffc/'ffc.h')
    if result.returncode not in (0, 1) or state == 'due':
        raise RuntimeError('stage did not complete')
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffc', required=True, type=Path)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--series', required=True, type=lambda s: datetime.strptime(s, '%Y%m%d').strftime('%Y%m%d'))
    parser.add_argument('--cpus', type=int, nargs='+', default=[4, 3])
    args = parser.parse_args()
    args.root.mkdir(parents=True, exist_ok=True)
    failed = False
    with open(args.root/'.daily.lock', 'a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        for core in args.cpus:
            folder = args.root / f'daily-cpu{core}-{args.series}'
            try:
                state = advance(folder, core, args.ffc)
                print(f'CPU {core}: {state}', flush=True)
                failed |= state == 'fail'
            except (OSError, ValueError, RuntimeError, KeyError, ArithmeticError) as err:
                print(f'CPU {core}: {err}', file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
