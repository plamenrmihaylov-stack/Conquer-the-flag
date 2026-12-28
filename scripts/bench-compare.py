#!/usr/bin/env python3
"""Noise floor and baseline-vs-candidate comparison from scripts/run-bench.sh result files.

    scripts/bench-compare.py --aa A1.txt A2.txt [A3.txt ...]
    scripts/bench-compare.py --baseline B1.txt B2.txt ... --candidate C1.txt C2.txt ...

--aa        runs of ONE binary. Prints, per dataset and parser, each run's MB/s, the median
            and the noise floor: (max - min) / median, in percent.
--baseline / --candidate
            prints the medians, the change in percent, the larger within-group spread
            and whether the change is outside it (diagnostic only).
--dataset NAME --parser NAME with all three groups applies step 7 using separate A/A floors.

A change inside the noise floor is "not distinguishable", whatever its sign. More runs
narrow a median; they do not narrow the floor of the machine.

The canonical rows are the FIRST `fastfloat` row and the `ffc` row of each dataset, as in
scripts/run-bench.sh. Standard library only.
"""
import argparse
import filecmp
import subprocess
import tempfile
from decimal import Decimal
import re
import statistics
import sys

ROW = re.compile(r'^(ffc|fastfloat)\s*:\s*([0-9.]+) MB/s')
SECTION = re.compile(r'^===== (.+) =====$')


def read(path):
    """{(dataset, parser): MB/s} for one result file."""
    out, dataset = {}, None
    with open(path) as f:
        for line in f:
            m = SECTION.match(line.strip())
            if m:
                dataset = m.group(1)
                continue
            m = ROW.match(line)
            if m and dataset and (dataset, m.group(1)) not in out:   # first fastfloat row only
                out[(dataset, m.group(1))] = Decimal(m.group(2))
    if not out:
        sys.exit(f'{path}: no benchmark rows found')
    return out


def group(paths):
    """{(dataset, parser): [MB/s per run]} keeping file order."""
    runs = [read(p) for p in paths]
    keys = list(runs[0])
    for path, run in zip(paths, runs):
        missing = [k for k in keys if k not in run]
        if missing:
            sys.exit(f'{path}: missing rows {missing}')
    return {k: [r[k] for r in runs] for k in keys}


def spread(values):
    return (max(values) - min(values)) / statistics.median(values) * 100


DATASETS = {'random': 'random [0,1]', 'canada': 'canada.txt', 'mesh': 'mesh.txt'}
PARSERS = ('ffc', 'fastfloat')


def check_inputs(groups):
    seen = set()
    environment = set()
    hashes = []
    order = []
    for index, paths in enumerate(groups):
        if len(paths) < 3:
            sys.exit('gate requires at least three runs per group')
        binaries = set()
        for path in paths:
            with open(path) as f:
                header = [f.readline().strip() for _ in range(4)]
            stamp = re.search(r'(\d{8})-\d{6}$', header[0])
            binary = re.search(r'sha256: ([0-9a-f]{16,64})\s+.*pinned: (\d+)$', header[3])
            if not stamp or not binary or not header[1].startswith('# host:') or not header[2].startswith('# compiler:'):
                sys.exit(f'{path}: missing benchmark metadata')
            if stamp[0] in seen:
                sys.exit(f'{path}: duplicate run timestamp')
            seen.add(stamp[0])
            order.append((stamp[0], index))
            environment.add((stamp[1], header[1], header[2], binary[2]))
            binaries.add(binary[1])
        if len(binaries) != 1:
            sys.exit('mixed binaries within one group')
        hashes.append(binaries.pop())
    if len(environment) != 1 or hashes[0] != hashes[1]:
        sys.exit('use the same day, machine, compiler, core and A/A baseline')
    sequence = [index for _, index in sorted(order) if index]
    if any(x == y for x, y in zip(sequence, sequence[1:])):
        sys.exit('baseline and candidate runs must alternate')
    return hashes[1] == hashes[2]


def gate(a):
    identical = check_inputs((a.aa, a.baseline, a.candidate))
    aa, base, cand = map(group, (a.aa, a.baseline, a.candidate))
    target = DATASETS[a.dataset], a.parser
    failures = ['identical baseline and candidate binary hashes'] if identical else []
    print('dataset        parser     baseline candidate  change %  A/A %  baseline spread %  candidate spread %')
    for dataset in DATASETS.values():
        for parser in PARSERS:
            k = dataset, parser
            if any(k not in g or min(g[k]) <= 0 for g in (aa, base, cand)):
                sys.exit(f'missing or nonpositive throughput for {k}')
            b, c = statistics.median(base[k]), statistics.median(cand[k])
            change = (c - b) * 100 / b
            floor = spread(aa[k])
            print(f'{dataset:<14} {parser:<10} {b:8.1f} {c:9.1f} {change:+9.2f} {floor:6.2f}'
                  f' {spread(base[k]):18.2f} {spread(cand[k]):19.2f}')
            if k == target:
                if change < 2 or change <= floor:
                    failures.append(f'{dataset} {parser} must gain at least 2% and exceed A/A')
            elif change < -floor - 1:
                failures.append(f'{dataset} {parser} regression exceeds A/A plus 1 percentage point')
    if failures:
        print('REJECT — ' + ', '.join(failures))
        return 1
    print('Timing gate passed. Independent mechanism verification required.')
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--aa', nargs='+', metavar='FILE')
    ap.add_argument('--baseline', nargs='+', metavar='FILE')
    ap.add_argument('--candidate', nargs='+', metavar='FILE')
    ap.add_argument('--check-code', nargs=2, metavar=('BASE', 'CAND'))
    ap.add_argument('--dataset', choices=DATASETS)
    ap.add_argument('--parser', choices=PARSERS)
    a = ap.parse_args()
    if a.check_code:
        if any((a.dataset, a.parser, a.aa, a.baseline, a.candidate)):
            ap.error('--check-code is a standalone preflight')
        with tempfile.TemporaryDirectory() as tmp:
            files = [f'{tmp}/base', f'{tmp}/candidate']
            for binary, output in zip(a.check_code, files):
                subprocess.run(['objcopy', '-O', 'binary', '--only-section=.text', binary, output], check=True)
            if filecmp.cmp(*files, shallow=False):
                sys.exit('REJECT — identical .text sections. Skip timing.')
        return 0
    if a.dataset or a.parser:
        if not all((a.dataset, a.parser, a.aa, a.baseline, a.candidate)):
            ap.error('gate requires --dataset --parser --aa --baseline --candidate')
        return gate(a)

    if a.aa and not (a.baseline or a.candidate):
        if len(a.aa) < 2:
            sys.exit('--aa needs at least two runs of the same binary')
        print(f'A/A noise floor, {len(a.aa)} runs of one binary: (max - min) / median')
        print(f'{"dataset":<14} {"parser":<10} {"runs MB/s":<40} {"median":>9} {"floor %":>8}')
        for (dataset, parser), v in group(a.aa).items():
            runs = ' '.join(f'{x:.0f}' for x in v)
            print(f'{dataset:<14} {parser:<10} {runs:<40} {statistics.median(v):>9.1f} {spread(v):>8.1f}')
        return
    if not (a.baseline and a.candidate) or a.aa:
        ap.error('give --aa FILES, or --baseline FILES --candidate FILES')
    if len(a.baseline) < 2 or len(a.candidate) < 2:
        sys.exit('need at least two baseline and two candidate runs, taken alternately')

    base, cand = group(a.baseline), group(a.candidate)
    print(f'baseline {len(a.baseline)} runs, candidate {len(a.candidate)} runs; medians in MB/s')
    print(f'{"dataset":<14} {"parser":<10} {"baseline":>9} {"candidate":>10} {"change %":>9} {"spread %":>8}  diagnostic')
    for key, b in base.items():
        if key not in cand:
            sys.exit(f'candidate runs have no row for {key}')
        c = cand[key]
        mb, mc = statistics.median(b), statistics.median(c)
        change = (mc - mb) / mb * 100
        floor = max(spread(b), spread(c))
        verdict = 'outside observed spread' if abs(change) > floor else 'not distinguishable'
        print(f'{key[0]:<14} {key[1]:<10} {mb:>9.1f} {mc:>10.1f} {change:>+9.1f} {floor:>8.1f}  {verdict}')
    print('Only the row of the parser you changed is the result; the other parser is the control.')


if __name__ == '__main__':
    sys.exit(main())
