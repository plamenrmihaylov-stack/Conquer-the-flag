"""Read-only, per-process Intel PMU check. Does not establish TMA capability."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def counts(csv):
    found = {}
    for line in csv.splitlines():
        fields = line.split(',')
        if len(fields) < 3 or not fields[0].strip().isdigit():
            continue
        for event in ('cycles', 'instructions'):
            if fields[2].strip().split(':')[0] == event or f'/{event}/' in fields[2]:
                found[event] = int(fields[0])
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cpu', required=True, type=int)
    args = ap.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    devices = [p.name for p in Path('/sys/bus/event_source/devices').iterdir()
               if p.name in ('cpu', 'cpu_core', 'cpu_atom')]
    r = subprocess.run(['perf','stat','-x,','-e','cycles:u,instructions:u','--',
                        sys.executable,'-c','sum(range(2000000))'],
                       env=dict(os.environ, LC_ALL='C'), capture_output=True, text=True)
    events = counts(r.stderr)
    passed = bool(devices and r.returncode == 0 and all(events.get(k,0)>0 for k in ('cycles','instructions')))
    print(json.dumps(dict(cpu=args.cpu, pmus=devices, counters=events, verified=passed)))
    if not passed:
        print(r.stderr, file=sys.stderr)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
