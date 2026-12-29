"""Sample only the pinned benchmark process. Raw perf data stays local."""
import base64, collections, datetime, fcntl, hashlib, json, os, pathlib, re, subprocess, sys, tempfile
P = pathlib.Path
root = P.cwd()
bench = root/'simple_fastfloat_benchmark'
binary = bench/'build/gcc/benchmarks/benchmark'
repo = 'plamenrmihaylov-stack/Conquer-the-flag'
branch = 'ffc-telemetry'
def sample(row, folder):
    args = [] if row=='random' else ['-f',str(bench/'data'/f'{row}.txt')]
    data = str(P(folder)/row)
    subprocess.run(['perf','record','-q','-e','cpu-clock:u','-F','199','--user-callchains',
                    '--call-graph','dwarf,8192','-o',data,'--',str(binary),*args],
                   stdout=subprocess.DEVNULL,check=True,timeout=120)
    raw = subprocess.check_output(['perf','script','-i',data,'-F','comm,time,ip,sym,dso,event'],text=True,errors='replace')
    stacks=collections.Counter()
    for block in re.split(r'\n\s*\n',raw.strip()):
        lines=block.strip().splitlines()
        if not lines or lines[0].split()[0]!='benchmark': continue
        frames=[]
        for line in lines[1:]:
            m=re.match(r'\s*[\da-f]+\s+(.+?)\s+\(.*\)\s*$',line)
            name=re.sub(r'\+0x[0-9a-f]+$','',m[1]) if m else '[unknown]'
            if any(x in name for x in ('/','@','\\',';')) or len(name)>1024: name='[unknown]'
            frames.append(name)
        stacks[';'.join(reversed(frames)) or '[unknown]']+=1
    if not stacks or not any('ffc' in k for k in stacks): raise RuntimeError(f'{row}: missing FFC stacks')
    print(row,sum(stacks.values()),'samples')
    return stacks

def api(path,body=None):
    cmd=[os.environ.get('FFC_GH','gh.exe'),'api','repos/'+repo+'/'+path]
    if body: cmd+=['-X','PUT','--input','-']
    return json.loads(subprocess.check_output(cmd,input=json.dumps(body).encode() if body else None,timeout=60))

def main():
    os.sched_setaffinity(0,{3})
    with open('Stage05/stress_test_results/.daily.lock','a') as lock,tempfile.TemporaryDirectory() as folder:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: sys.exit('Stage05 active. Skipping capture.')
        sha=hashlib.sha256(binary.read_bytes()).hexdigest()
        if '--publish' in sys.argv and sha!=os.environ['FFC_PROFILE_SHA']: sys.exit('Binary changed. Review before publishing.')
        doc=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),sha=sha,
                 rows={r:sample(r,folder) for r in ('random','canada','mesh')})
    payload=json.dumps(doc,separators=(',',':')).encode()
    if len(payload)>900000: sys.exit('Oversized capture')
    if '--publish' in sys.argv:
        path='contents/ffc-samples.json'
        current=api(path+'?ref='+branch)
        if current['type']!='file': sys.exit('Unexpected destination')
        previous=json.loads(base64.b64decode(current['content']))
        if previous['sha']!=sha or previous['utc']>=doc['utc']: sys.exit('Unexpected feed revision')
        point={'utc':previous['utc']}
        for row,stacks in previous['rows'].items():
            point[row]=[sum(v for k,v in stacks.items() if re.search(r'(?:^|;)(?:ffc_|findmax_ffc\()',k)),sum(stacks.values())]
        doc['history']=(previous.get('history',[])+[point])[-47:]
        payload=json.dumps(doc,separators=(',',':')).encode()
        if len(payload)>950000: sys.exit('Oversized feed')
        api(path,dict(branch=branch,sha=current['sha'],message='Refresh FFC CPU samples',
                      content=base64.b64encode(payload).decode()))
    else: P('telemetry/snapshot.json').write_bytes(payload)
if __name__=='__main__': main()
