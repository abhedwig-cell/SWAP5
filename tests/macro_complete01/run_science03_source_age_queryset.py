"""Bound the observed source quadrature error at every actual candidate query."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_common_contact import GAUSS
from run_science03_integrated_reference_candidate import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03_geometry import RES
from run_science03 import RECORD,COMPILER,command,sha

RAW=PREVIOUS.parent/'source-age-queryset';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-source-age-queryset';folder.mkdir(exist_ok=False)
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());library=Path(native['library'])
    assert sha(library)==native['library_sha256']
    source=Path(__file__).with_name('science03_integrated_flux_reference.f90')
    exe=folder/'reference.exe';flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,library,'-o',exe],folder)
    result=dict(build=row,flags=flags,native=native,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe))
    if row['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert row['returncode']==0,row


def child(opt,n):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    c=case['candidate'];a=c['history']['anchor']
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    identity=json.loads((PREVIOUS.parent/'reference-history'/(opt+'-final.bin')).read_bytes()[40:])['identity']
    queries={1.}
    for node,_ in GAUSS:
        s=(node+1)/2;queries.add(s)
        for another,_ in GAUSS:
            v=(another+1)/2;queries.add(s*(1-v*v))
    fractions=sorted(queries)
    nodes=gauss(n)
    rows=[(a['time'],a['reference'],a['theta'],c['theta'],a['level'],c['macro']/.05,c['time']-a['time'],
           identity['gamma'],cal['smax'],cal['alpha'],cal['factor'],identity['normalized_range']),
          (n,len(a['cohorts']))]+list(nodes)
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    rows+=[tuple(frame[k] for k in keys) for frame in a['cohorts']]
    rows+=[(len(fractions),)]+[(s,) for s in fractions]
    path=RAW/(opt+'-'+str(n)+'-input.txt');path.write_text('\n'.join(' '.join(map(str,row)) for row in rows)+'\n')
    receipt=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(receipt['executable'])==receipt['executable_sha256']
    env=dict(os.environ,PATH=str(Path(receipt['native']['library']).parent)+os.pathsep+str(COMPILER.parent)+os.pathsep+os.environ.get('PATH',''),PYTHONDONTWRITEBYTECODE='1')
    r=subprocess.run([receipt['executable'],str(path),'1','2'],capture_output=True,text=True,env=env,timeout=20)
    result=dict(optimization=opt,order=n,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin)
    (RAW/(opt+'-'+str(n)+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    values=[list(map(float,row.split())) for row in r.stdout.splitlines()]
    assert len(values)==len(fractions) and all(len(row)==3 and row[-1]<=20000 for row in values)
    result.update(rows=values,query_fractions=fractions,queries=len(fractions),work=values[-1][-1])
    (RAW/(opt+'-'+str(n)+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,order=n,queries=len(fractions),work=result['work'],seconds=result['seconds'])))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            build(opt)
            for n in (16,32,64):
                t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(n)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
