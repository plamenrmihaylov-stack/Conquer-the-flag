"""Run the checked Stage05 protocol on Linux with a local FFC header."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

LEVELS = [10**i for i in range(6, 10)]
FLAGS = '-O3 -march=native -DFFC_ROUNDS_TO_NEAREST -std=c99 -D_POSIX_C_SOURCE=200809L'.split()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(rows):
    results = []
    for n in LEVELS:
        group = [r for r in rows if r['operations'] == n]
        if len(group) != 3 or len({r['sum'] for r in group}) != 1:
            raise ValueError('incomplete or inconsistent trials')
        rates = [n * 1000 / r['ns'] for r in group]
        mean = statistics.mean(rates)
        if n == LEVELS[0]:
            base = mean
        cv = 100 * statistics.stdev(rates) / mean
        loss = 100 * (base - mean) / base
        results.append(dict(operations=n, mean_mops=mean, cv_pct=cv,
                            loss_pct=loss, passed=cv <= 5 and loss <= 20))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffc', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--cpu', type=int, default=3)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    args.out.mkdir(parents=True, exist_ok=False)
    src = Path(__file__).with_name('validated.c')
    cpu = next(x.split(':', 1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines()
               if x.startswith('model name'))
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'stress'
        subprocess.run(['gcc', *FLAGS, '-I', args.ffc, src, '-o', exe, '-lm'], check=True)
        data = dict(cpu=cpu, core=args.cpu, flags=FLAGS, compiler=subprocess.check_output(
            ['gcc', '--version'], text=True).splitlines()[0], source=digest(src),
            header=digest(args.ffc / 'ffc.h'), binary=digest(exe), start_utc=time.strftime(
                '%Y-%m-%dT%H:%M:%SZ', time.gmtime()), load=os.getloadavg(), trials=[], status='incomplete')
        log = args.out / 'results.json'

        def save():
            log.write_text(json.dumps(data, indent=2) + '\n')

        save()
        for n in LEVELS:
            # Same warmup for every level. No measured trial is discarded.
            for i in range(4):
                size = n if i else 10_000_000
                ns, total = subprocess.check_output([exe, str(size)], timeout=600, text=True).split()
                if int(ns) <= 0:
                    raise ValueError('invalid duration')
                data['trials'].append(dict(operations=size, level=n, trial=i, ns=int(ns), sum=total))
                save()
                print(n, i, round(size * 1000 / int(ns), 3), flush=True)
        data['summary'] = summarize([r for r in data['trials'] if r['trial']])
        ok = all(r['passed'] for r in data['summary'])
        data['status'] = 'pass' if ok else 'fail'
        save()
        return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
