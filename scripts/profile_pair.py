#!/usr/bin/env python3
"""Collect pinned user-cycle samples for the two timed benchmark binaries."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, errors='replace')


def samples(lines):
    counts = Counter()
    for line in lines:
        name = line.strip()
        if not name or name.startswith('#'):
            continue
        counts['total'] += 1
        if re.match(r'^(?:findmax_ffc\b|ffc_)', name):
            counts['ffc'] += 1
        elif re.match(r'^(?:double )?findmax_fastfloat(?:<char>|\()', name):
            counts['fastfloat'] += 1
    if not counts['total'] or not counts['ffc'] or not counts['fastfloat']:
        raise ValueError('missing parser samples, check symbols and capture duration')
    return {**counts, 'self_percent': {
        key: 100 * counts[key] / counts['total'] for key in ('ffc', 'fastfloat')
    }}


def collect(binary, args, dest):
    prefix = ['taskset', '-c', str(args.cpu), str(binary), *args.workload]
    stat = run('perf', 'stat', '-x', ',', '-e', 'cycles:u,instructions:u,branches:u,branch-misses:u',
               '--', *prefix)
    (dest / 'stat.csv').write_text(stat.stderr)
    if stat.returncode or '<not ' in stat.stderr or not all(
            event + ':u' in stat.stderr for event in ('cycles', 'instructions', 'branches', 'branch-misses')):
        raise ValueError('incomplete hardware counts, see stat.csv')
    data = str(dest / 'perf.data')
    record = run('perf', 'record', '-e', 'cycles:u', '-F', '999', '-o', data, '--', *prefix)
    (dest / 'record.log').write_text(record.stderr)
    if record.returncode:
        raise ValueError('sampling failed, see record.log')
    decoded = run('perf', 'script', '--demangle', '-i', data, '-F', 'sym')
    if decoded.returncode:
        raise ValueError(decoded.stderr)
    (dest / 'symbols.txt').write_text(decoded.stdout)
    return samples(decoded.stdout.splitlines())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('baseline', type=Path)
    ap.add_argument('candidate', type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--cpu', default=3, type=int)
    ap.add_argument('--dataset', choices=['random', 'mesh', 'canada'], default='random')
    ap.add_argument('--data', type=Path, default=Path(__file__).resolve().parents[1] /
                    'simple_fastfloat_benchmark/data')
    a = ap.parse_args()
    a.workload = []
    if a.dataset != 'random':
        fixture = a.data / (a.dataset + '.txt')
        if not fixture.is_file():
            ap.error('missing dataset file')
        a.workload = ['-f', str(fixture.resolve())]
    binaries = {k: getattr(a, k).resolve() for k in ('baseline', 'candidate')}
    hashes = {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in binaries.items()}
    a.out.mkdir(parents=True, exist_ok=False)
    result = dict(cpu=a.cpu, dataset=a.dataset, sha256=hashes, status='unavailable',
                  event='cycles:u', captures=[])
    try:
        result['perf'] = run('perf', '--version').stdout.strip()
        probe = run('taskset', '-c', str(a.cpu), 'perf', 'stat', '-x', ',', '-e', 'cycles:u',
                    '--', 'true')
        (a.out / 'probe.txt').write_text(probe.stderr)
        if probe.returncode or not re.search(r'^\s*\d+,[^,]*,cycles:u,', probe.stderr, re.M):
            result['reason'] = 'cycles:u probe failed, see probe.txt'
            return 3
        if hashes['baseline'] == hashes['candidate']:
            result['reason'] = 'identical binaries'
            return 1
        for i in range(1, 4):
            for variant, binary in binaries.items():
                dest = a.out / f'{variant}-{i}'
                dest.mkdir()
                counts = collect(binary, a, dest)
                result['captures'].append(dict(variant=variant, repetition=i, samples=counts))
        result['status'] = 'collected'
        return 0
    except (OSError, ValueError) as exc:
        result['reason'] = str(exc)
        return 3
    finally:
        summary = json.dumps(result, indent=2)
        (a.out / 'summary.json').write_text(summary + '\n')
        print(summary)


if __name__ == '__main__':
    sys.exit(main())
