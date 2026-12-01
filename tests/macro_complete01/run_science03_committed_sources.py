"""Independent committed-source continuation and self-contained native checks."""
from dataclasses import asdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_committed_sources import CommittedSourceOwner
from science03_source_age_history import SourceAgeOwner
from science03_cut_aware_water import CutAwareWater
from run_science03_cut_aware_water import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03_geometry import RES
from run_science03 import RECORD,COMPILER,command,sha

RAW=PREVIOUS.parent/'committed-sources';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-committed-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).with_name('science03_committed_reference.f90');exe=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,'-o',exe],folder)
    result=dict(build=row,flags=flags,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe))
    if row['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert row['returncode']==0,row


def child(opt):
    begin=time.monotonic();native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    recorded=json.loads((PREVIOUS/(opt+'-result.json')).read_text());anchor_hash=recorded['anchor_sha256']
    old_water=CutAwareWater(Soil(native,1),cal,anchor_hash)
    old_point=old_water.restore((PREVIOUS/(opt+'-final.bin')).read_bytes());history=old_point.history
    owner=CommittedSourceOwner(Soil(native,1),cal,anchor_hash)
    assert owner.reference(history)[0]==old_point.reference
    dt=old_point.time-history.anchor.time
    state,info=owner.extend_prescribed(history,old_point.time+dt/2,
        old_point.theta+(old_point.theta-history.anchor.theta)/2,
        history.level+(history.level-history.anchor.level)/2)
    times=sorted(set([history.anchor.time,old_point.time,state.time,
        math_next(old_point.time,-1),math_next(old_point.time,1)]+[old_point.time+v for v in (-1e-4,-1e-7,-1e-10,-1e-13,1e-13,1e-10,1e-7,1e-4)]))
    rows=[]
    for t in times:
        value,work=owner.reference(state,t);rows.append(dict(time=t,reference=value,work=work['work_evaluations']))
    assert all(x['reference']<=y['reference'] for x,y in zip(rows,rows[1:]))
    body=owner.native(state);(RAW/(opt+'-component.bin')).write_bytes(body)
    fresh=CommittedSourceOwner(Soil(native,1),cal,anchor_hash);cold=fresh.restore(body)
    assert fresh.native(cold)==body and [fresh.reference(cold,t)[0] for t in times]==[r['reference'] for r in rows]
    previous=SourceAgeOwner(Soil(native,1),cal,anchor_hash)
    try:previous.restore(body)
    except ValueError:pass
    else:raise AssertionError('Changed committed-source identity accepted')
    first_native=owner.native(history)
    old_native=previous.native(history)
    try:owner.restore(old_native)
    except ValueError:pass
    else:raise AssertionError('Old source native silently imported')
    birth_checks=[]
    frame=history.future[0]
    for f in (.1,.4,.7,1.):
        x=frame.left+(frame.right-frame.left)*f
        before=owner.birth_reference(history,len(history.anchor.cohorts),x)[0]
        after=owner.birth_reference(state,len(history.anchor.cohorts),x)[0]
        assert before==after
        birth_checks.append(dict(fraction=f,reference=before))
    inputs=[(history.anchor.time,history.anchor.reference,.95,owner.gamma,owner.seed.smax,owner.seed.alpha,owner.seed.range,.405),
            (len(history.anchor.cohorts),len(state.future),len(owner.source_nodes),len(owner.nodes),len(times))]
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    inputs+=[tuple(asdict(frame)[k] for k in keys) for frame in history.anchor.cohorts]
    inputs+=[(f.begin,f.end,f.theta0,f.theta1,f.left,f.right) for f in state.future]
    inputs+=list(owner.source_nodes)+list(owner.nodes)+[(t,) for t in times]
    def number(x):return str(Decimal.from_float(x)) if isinstance(x,float) else str(x)
    input_path=RAW/(opt+'-input.txt');input_path.write_text('\n'.join(' '.join(number(x) for x in row) for row in inputs)+'\n')
    receipt=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(receipt['executable'])==receipt['executable_sha256']
    r=subprocess.run([receipt['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    reference=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
    (RAW/(opt+'-reference.json')).write_text(json.dumps(reference,indent=2)+'\n');assert r.returncode==0,reference
    values=[list(map(float,row.split())) for row in r.stdout.splitlines()]
    assert len(values)==len(times) and all(len(row)==3 and row[-1]<=20000 for row in values)
    error=max(abs(x['reference']-y[1]) for x,y in zip(rows,values));assert error<2e-15
    result=dict(optimization=opt,seconds=time.monotonic()-begin,first_accepted_endpoint_counter_exact=True,
        prescribed_extension=asdict(state),extension_info=info,rows=rows,birth_reference_unchanged=birth_checks,
        component_native_roundtrip_and_reference_exact=True,foreign_rule_refused_both_directions=True,
        independent_real128_values=values,max_independent_difference=error,
        native_sha256=hashlib.sha256(body).hexdigest(),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_committed_sources.py')),
        scope='Reference/material continuation across a committed frame only; second physical path is prescribed, not a water solve.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],max_independent_difference=error,queries=len(times))))


def math_next(value,direction):
    import math
    return math.nextafter(value,math.inf if direction>0 else -math.inf)


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            build(opt);t=time.monotonic()
            r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
