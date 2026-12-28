"""Rebuild the descriptive A/A tables and plot with Python 3.10+."""
import csv
from pathlib import Path
import re
from statistics import median as med, quantiles

root = Path(__file__).resolve().parent
datasets = ['random [0,1]', 'canada.txt', 'mesh.txt']
parsers = ['ffc', 'fastfloat']
files = sorted((root / 'bench-results').glob('*-aa??.txt'))
if len(files) != 18:
    raise ValueError('expected 18 runs')
runs = []
for i, path in enumerate(files, 1):
    text = path.read_text()
    if f'sha256: b3b443b96b687c48  tag: aa{i:02d}  pinned: 3' not in text:
        raise ValueError(path)
    run = {}
    sections = re.split(r'^===== (.*?) =====$', text, flags=re.M)
    if sections[1::2] != datasets:
        raise ValueError(path)
    for ds, body in zip(datasets, sections[2::2]):
        for parser in parsers:
            match = re.search(r'^' + parser + r'\s*:\s*([\d.]+) MB/s.*?([\d.]+) Mfloat/s', body, re.M)
            if not match:
                raise ValueError((path, ds, parser))
            run[ds, parser] = tuple(map(float, match.groups()))
    runs.append(run)

def change(a, b):
    return 100 * (b / a - 1)

def spread(v):
    return 100 * (max(v) - min(v)) / med(v)

def interval(v):
    return '–'.join(f'{f(v):.2f}' for f in (min, max))

with (root / 'runs.csv').open('w', newline='') as out:
    writer = csv.writer(out)
    writer.writerow(['run', 'dataset', 'parser', 'MB/s', 'Mfloat/s'])
    for i, run in enumerate(runs, 1):
        for key, values in run.items():
            writer.writerow([i, *key, *values])

rows, gaps = [], []
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 680" width="840" height="680" font-family="sans-serif" fill="#172c41">',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<text x="25" y="32" font-size="21">Throughput by run · MB/s</text>',
       '<text x="540" y="32" fill="#006e65">● ffc</text><text x="640" y="32" fill="#a94310">● fastfloat</text>']
for j, ds in enumerate(datasets):
    name = ds.split('.')[0].split()[0]
    series = [[r[ds,p][0] for r in runs] for p in parsers]
    low = min(map(min,series)) // 100 * 100
    high = (max(map(max,series)) // 100 + 1) * 100
    top = 83 + 204*j
    svg.append(f'<text x="25" y="{top-13}" font-weight="bold">{name}</text>')
    for t in range(3):
        y = top + t*68
        svg.append(f'<text x="22" y="{y+5}" font-size="13">{high-(high-low)*t/2:.0f}</text><path d="M75 {y}h730" stroke="#cbd7df"/>')
    for i in range(18):
        svg.append(f'<text x="{80+i*42}" y="{top+157}" text-anchor="middle" font-size="12">{i+1}</text>')
    for p,v,color in zip(parsers,series,['#006e65','#a94310']):
        points = [(80+i*42, top+136*(high-x)/(high-low)) for i,x in enumerate(v)]
        coords = ' '.join(f'{x},{y:.1f}' for x,y in points)
        svg.append(f'<polyline points="{coords}" stroke="{color}" fill="none" stroke-width="2"/>')
        for x,y in points:
            svg.append(f'<circle cx="{x}" cy="{y:.1f}" r="3.5" fill="{color}"/>')
        q = quantiles(v,n=4,method='inclusive')
        blocks = [spread(v[i:i+3]) for i in range(0,18,3)]
        floats = med(r[ds,p][1] for r in runs)
        drift = change(med(v[:6]),med(v[-6:]))
        order = change(med(v[::2]),med(v[1::2]))
        rows.append(f'| {name} | {p} | {med(v):.1f} | {floats:.2f} | {q[0]:.1f}–{q[2]:.1f} | {spread(v):.2f} | {interval(blocks)} | {drift:+.2f} | {order:+.2f} |')
    paired = [change(b,a) for a,b in zip(*series)]
    gaps.append(f'| {name} | {med(paired):+.2f}% | {interval(paired)} | {sum(x>0 for x in paired)}/18 |')
(root/'throughput.svg').write_text('\n'.join(svg+['</svg>']))
(root/'tables.md').write_text('''| Dataset | Parser | Median MB/s | Median Mfloat/s | Middle 50% MB/s | A/A % | Three-run floors % | Late vs early % | Even vs odd % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
'''+'\n'.join(rows)+'''

| Dataset | Median paired ffc difference | Range % | Runs with ffc ahead |
|---|---:|---:|---:|
'''+'\n'.join(gaps)+'\n')
