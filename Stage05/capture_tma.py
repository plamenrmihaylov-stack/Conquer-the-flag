"""Intel Linux Stage05 slot profiling, separate from daily performance trials."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

from tma_noise import ROOTS, analyze
from validated import digest, parse_block

HERE = Path(__file__).resolve().parent


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def command(tool, core, group):
    from topdown.collector.toplev import ToplevOptions, ToplevRunner
    options = ToplevOptions(level=2, interval_ms=1000, cpu_type=group,
                            extra_args=['-C', str(core)])
    cmd = ToplevRunner(tool, options).build_command()
    if cmd.count('-C') != 1 or cmd[cmd.index('-C')+1] != str(core) or '-a' in cmd:
        raise ValueError('unexpected collector scope')
    return cmd


def probe(core, folder):
    # Count on the selected logical CPU, the same scope needed by toplev.
    result = subprocess.run(['perf', 'stat', '-C', str(core), '-x,', '-e', 'cycles:u',
                             '--', 'sleep', '0.1'], capture_output=True, text=True)
    (folder/'probe.txt').write_text(result.stderr)
    return result.returncode == 0 and any(
        row.split(',')[0].strip().isdigit() and 'cycles' in row
        for row in result.stderr.splitlines())


def capture(a, info):
    from importlib.metadata import version
    from topdown.collector.csv_parser import parse_output, sample_scope_labels
    from topdown.transfer import validate_document
    ver = version('topdown-profiler')
    if ver != '0.3.3':
        raise ValueError('use topdown-profiler 0.3.3')
    reference = json.loads(a.reference.read_text())
    if (reference['core'] != a.cpu or reference['binary'] != digest(a.binary)
            or reference['source'] != digest(HERE/'validated.c')
            or reference['cpu'] != info['cpu_model']):
        raise ValueError('reference core, CPU, binary or source mismatch')
    tool = shutil.which('toplev.py')
    if not tool:
        raise ValueError('pmu-tools toplev.py missing')
    cmd = command(tool, a.cpu, a.group)
    # Record actual affinity after exec into the pinned wrapper, before the C loop.
    wrapper = ('import os,sys; from pathlib import Path; '
               'mask=os.sched_getaffinity(0); Path(sys.argv[1]).write_text(str(sorted(mask))); '
               'sys.exit(4) if mask!={int(sys.argv[2])} else os.execv(sys.argv[3],sys.argv[3:])')
    cmd += ['--','taskset','-c',str(a.cpu),sys.executable,'-c',wrapper,
            str(a.out/'affinity.txt'),str(a.cpu),str(a.binary.resolve()),'1000000000']
    info.update(collector=ver, toplev_sha256=digest(Path(tool)), command=cmd,
                binary=reference['binary'], source=reference['source'], flags=reference['flags'],
                compiler=reference['compiler'], header=reference['header'])
    start = dt.datetime.now(dt.timezone.utc)
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    end = dt.datetime.now(dt.timezone.utc)
    for name in ('stdout','stderr'):
        (a.out/name).write_text(getattr(proc,name))
    if proc.returncode or (a.out/'affinity.txt').read_text() != str([a.cpu]):
        raise ValueError('collection or workload affinity verification failed')
    lines = [line for line in proc.stdout.splitlines()
             if len(line.split()) == 3 and line.split()[0].isdigit() and line.split()[1].isdigit()]
    trials = parse_block(10**9, '\n'.join(lines))
    expected = [t['sum'] for t in reference['trials'] if t['level']==10**9]
    if [t['sum'] for t in trials] != expected:
        raise ValueError('workload output does not match reference')
    samples = parse_output(proc.stderr)
    labels = sample_scope_labels(samples, a.group)
    if not samples or any(s.cpu not in (None,a.cpu) or s.timestamp is None for s in samples):
        raise ValueError('missing intervals or mismatched CPU')
    labels.update(node='workstation', variant='checked', scope='cpu-wide',
                  logical_cpu=str(a.cpu), binary=reference['binary'])
    run = dict(run_id=str(uuid.uuid4()), process_name='stage05', level=2, system_wide=True,
               started_at=start.isoformat(), ended_at=end.isoformat(),
               duration_seconds=(end-start).total_seconds(), labels=labels)
    doc = dict(format='topdown-run', version=1, producer=dict(name='topdown-profiler',version=ver),
               run=run, samples=[{k:getattr(s,k) for k in
                   ('timestamp','cpu','metric_name','value','unit','status')} for s in samples])
    validate_document(doc)
    write(a.out/'export.json', doc)
    report = analyze(doc)
    report['sha256'] = digest(a.out/'export.json')
    write(a.out/'noise.json', report)
    info.update(status=report['status'], run_id=run['run_id'], windows=report['windows'])
    if report['status'] != 'invalid':
        info['slot_medians_pct'] = {s['metric']:s['median_percent'] for s in report['series']}
    return {'ok':0, 'review':1, 'invalid':2}[report['status']]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cpu', type=int, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--group', choices=['core','atom'])
    ap.add_argument('--binary', type=Path)
    ap.add_argument('--reference', type=Path)
    a = ap.parse_args()
    if bool(a.binary) != bool(a.reference):
        ap.error('supply both --binary and --reference, or neither for a probe')
    a.out.mkdir(parents=True, exist_ok=False)
    info = dict(status='unavailable', cpu=a.cpu, scope='cpu-wide', slot_medians_pct=dict.fromkeys(ROOTS))
    try:
        os.sched_setaffinity(0, {a.cpu})
        info['cpu_model'] = next(line.split(':',1)[1].strip() for line in
                                 Path('/proc/cpuinfo').read_text().splitlines() if line.startswith('model name'))
        info['siblings'] = Path(f'/sys/devices/system/cpu/cpu{a.cpu}/topology/thread_siblings_list').read_text().strip()
        info['pmus'] = sorted(p.name for p in Path('/sys/bus/event_source/devices').glob('cpu*'))
        if not probe(a.cpu, a.out) or not info['pmus']:
            raise ValueError('CPU PMU missing or CPU-wide cycles unavailable, see probe.txt')
        if not a.binary:
            info['status'] = 'cycles available, TMA unverified'
            return 0
        return capture(a, info)
    except (OSError, ValueError, ImportError, RuntimeError, KeyError, StopIteration, subprocess.SubprocessError) as err:
        info['reason'] = str(err)
        return 3
    finally:
        write(a.out/'status.json', info)
        print(json.dumps(info, indent=2))


if __name__ == '__main__':
    sys.exit(main())
