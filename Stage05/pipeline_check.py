"""Check both Stage05 cores and capture TMA only on a verified binary."""
import datetime
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from validated import FLAGS, digest
from tma_noise import ROOTS

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'stress_test_results'
DEVICES = Path('/sys/bus/event_source/devices')


def group(cpu, devices=DEVICES):
    if (devices/'cpu').exists() and not (devices/'cpu_core').exists():
        return []
    matches = []
    for kind in ('core', 'atom'):
        path = devices / ('cpu_' + kind) / 'cpus'
        if not path.exists():
            continue
        for part in path.read_text().strip().split(','):
            endpoints = list(map(int, part.split('-')))
            if endpoints[0] <= cpu <= endpoints[-1]:
                matches.append(kind)
    if len(matches) != 1:
        raise ValueError('Cannot verify hybrid PMU membership')
    return ['--group', matches[0]]


def check(cpu, folder):
    ref = RESULTS/f'daily-cpu{cpu}-20261228/stage-3/results.json'
    cmd = [sys.executable, str(HERE/'capture_tma.py'), '--cpu', str(cpu)]
    probe = folder/'probe'
    rc = subprocess.run(cmd+['--out',str(probe)],timeout=20,check=False).returncode
    info = json.loads((probe/'status.json').read_text())
    if rc:
        if rc == 3 and info.get('pmus') == [] and (probe/'probe.txt').exists():
            return info, 3
        return info, 2
    meta = json.loads(ref.read_text())
    ffc = HERE.parent/'ffc'
    if meta['core'] != cpu or meta['flags'] != FLAGS or meta['header'] != digest(ffc/'ffc.h') or meta['source'] != digest(HERE/'validated.c'):
        raise ValueError('Stage 3 inputs changed')
    args = group(cpu)
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/'stress'
        subprocess.run(['taskset','-c',str(cpu),'gcc',*FLAGS,'-I',str(ffc),
                        str(HERE/'validated.c'),'-o',str(exe),'-lm'],check=True,timeout=60)
        if digest(exe) != meta['binary']:
            raise ValueError('Stage 3 executable hash mismatch')
        out = folder/'capture'
        rc = subprocess.run(cmd+args+['--out',str(out),'--binary',str(exe),
                            '--reference',str(ref)],timeout=1830,check=False).returncode
        report = json.loads((out/'status.json').read_text())
        if rc == 0 and (report['status'] != 'ok' or
                        any(report['slot_medians_pct'].get(k) is None for k in ROOTS)):
            raise ValueError('Incomplete pipeline measurement')
        return report, rc if rc in (0,1) else 2


def main():
    os.umask(0o077)
    base = Path.home()/'.local/state/ffc-pipeline'
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run = base/now
    with (RESULTS/'.daily.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Skipped: validation lock busy')
            return 4
        run.mkdir(parents=True)
        reports = {}
        codes = []
        for cpu in (3,4):
            try:
                info, code = check(cpu,run/f'cpu{cpu}')
            except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
                info = dict(status='error',reason=str(error),slot_medians_pct=dict.fromkeys(ROOTS))
                code = 2
            reports[str(cpu)] = info
            codes.append(code)
            print(cpu,info['status'],info.get('reason',''))
        result = next((c for c in (2,1,3) if c in codes),0)
        summary = dict(start_utc=now,cpus=reports,exit_code=result)
        (run/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
        (run/'latest.tmp').write_text((run/'summary.json').read_text())
        (run/'latest.tmp').replace(base/'latest.json')
        return result


if __name__ == '__main__':
    sys.exit(main())
