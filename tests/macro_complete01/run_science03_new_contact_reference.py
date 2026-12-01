"""Independent raw-history real128 integration at the two resolved late points."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha

RAW=PREVIOUS.parent/'new-contact-reference';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-new-contact-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).with_name('science03_new_contact_reference.f90');exe=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,'-o',exe],folder);assert row['returncode']==0,row
    receipt=dict(build=row,flags=flags,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe),executable_sha256=sha(exe))
    (RAW/(opt+'-build.json')).write_text(json.dumps(receipt,indent=2)+'\n')


def child(opt,index,tol):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    point=[r for r in case['event']['rows'] if r['new_contact']['mode']=='COMPLETE_NEW_AGE_PARTITION'][index]
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();body=json.loads(payload[40:]);old=body['state'];h=old['history'];a=h['anchor'];identity=body['identity']['reference']
    cal=identity['calibration'];gamma=identity['gamma'];normal=identity['normalized_range'];tau=case['event']['duration'];d0=.405-old['theta']
    # Event constants are immutable point inputs, not reference implementations.
    from run_science03_stable_retention_fit import RAW as BUILDS,StableSoil
    soil=StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1);c=soil.coefficients()
    hbar=-(1-c[41]/(c[40]*d0)*__import__('math').log1p(c[40]*d0/c[41]))/c[40]
    P=.05+.001*(.5-hbar);width=(P*tau-.95*d0)/.05
    deficit=c[41]*(-point['head'])/(1+c[40]*point['head'])
    E=.12*c[2]*(1-(1-cal['factor'])*(deficit/normal)**cal['alpha'])
    nodes=identity['old_source_quadrature'];current=identity['quadrature']
    rows=[(old['time'],a['time'],gamma,.95,.405,cal['smax'],cal['alpha'],normal),
        (tau,point['fraction'],point['head'],E,width,d0),(len(a['cohorts']),len(h['future']),len(nodes),len(current))]
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    rows+=[tuple(b[k] for k in keys) for b in a['cohorts']]
    rows+=[tuple(b[k] for k in ('begin','end','theta0','theta1','left','right')) for b in h['future']]
    rows+=list(nodes)+list(current)
    def number(x):return str(Decimal.from_float(x)) if isinstance(x,float) else str(x)
    label=f'{opt}-{index}-{tol}';path=RAW/(label+'-input.txt')
    path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    receipt=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(receipt['executable'])==receipt['executable_sha256']
    r=subprocess.run([receipt['executable'],str(path),tol],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,index=index,tolerance=tol,seconds=time.monotonic()-begin,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),candidate_new_excess=point['new_excess'],point=point,source_sha256=sha(Path(__file__)))
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    values=list(map(float,r.stdout.split()));assert len(values)==6 and values[3]<=20000
    result['values']=values;result['difference_from_candidate']=values[0]-point['new_excess']
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,index=index,tolerance=tol,seconds=result['seconds'],work=values[3],rate=values[0],difference=result['difference_from_candidate'])))


if __name__=='__main__':
    if len(sys.argv)==4:child(*sys.argv[1:2],int(sys.argv[2]),sys.argv[3])
    else:
        for opt in ('O0','O2'):
            build(opt)
            for index in (0,1):
                for tol in ('2e-12','5e-13'):
                    begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(index),tol],capture_output=True,text=True,timeout=20)
                    (RAW/(f'{opt}-{index}-{tol}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                    print(r.stdout or r.stderr,flush=True);assert r.returncode==0
