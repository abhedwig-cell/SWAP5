"""Run the existing native geometry-provider regression in registered builds."""
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from run_science03_water_supported_geometry import RAW
from run_science03_geometry import RES
from run_science03 import REPO,COMPILER,command,sha


def child(opt):
    begin=time.monotonic();test=REPO/'tests/fpm/test_ppa_wu05_migmac02_provider_geometry.f90'
    folder=Path(RES[opt]['path'])/'worker-science03-supported-geometry-regression';folder.mkdir(exist_ok=True)
    mr=re.compile(r'^\s*module\s+(?!procedure\b)([a-z][a-z0-9_]*)',re.I|re.M)
    ur=re.compile(r'^\s*use(?:\s*,[^:]*)?(?:\s*::)?\s*([a-z][a-z0-9_]*)',re.I|re.M)
    owners={};sources={}
    paths=subprocess.check_output(['rg','--files','src','-g','*.f90'],text=True,cwd=REPO).splitlines()
    for label in sorted(paths):
        path=REPO/label;text=path.read_text(errors='ignore');sources[path]=text
        for m in mr.findall(text):owners[m.lower()]=path
    visited=set();active=set();ordered=[]
    def visit(path):
        if path in visited:return
        if path in active:raise ValueError('Module dependency cycle')
        active.add(path)
        for name in sorted(set(x.lower() for x in ur.findall(sources.get(path,path.read_text(errors='ignore'))))):
            if name in owners:visit(owners[name])
        active.remove(path);visited.add(path);ordered.append(path)
    visit(test);objects=[];logs=[]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    for src in ordered:
        obj=folder/(src.stem+'.o');r=command([COMPILER,*flags,'-c',src,'-o',obj],folder)
        logs.append(r);(RAW/(opt+'-regression-build-log.json')).write_text(json.dumps(logs,indent=2)+'\n')
        assert r['returncode']==0,r;objects.append(obj)
    exe=folder/'regression.exe';r=command([COMPILER,'-'+opt,*objects,'-o',exe],folder);logs.append(r)
    (RAW/(opt+'-regression-build-log.json')).write_text(json.dumps(logs,indent=2)+'\n');assert r['returncode']==0,r
    r=command([exe],folder);(RAW/(opt+'-regression-native.json')).write_text(json.dumps(r,indent=2)+'\n')
    assert r['returncode']==0 and 'PPA_WU05_MIGMAC02_PROVIDER_TRIAL_GEOMETRY=PASS' in r['stdout'],r
    result=dict(status='EXISTING_NATIVE_GEOMETRY_PROVIDER_DEFAULT_REGRESSION_PASSED',optimization=opt,
        seconds=time.monotonic()-begin,executable=str(exe),executable_sha256=sha(exe),compiler_sha256=sha(COMPILER),
        source_sha256={str(p.relative_to(REPO)):sha(p) for p in ordered},source_count=len(ordered),
        runner_sha256=sha(Path(__file__)),original_model_periods_launched=0)
    (RAW/(opt+'-regression-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','seconds','source_count')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-regression-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
