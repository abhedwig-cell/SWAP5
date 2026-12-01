"""Independent80digit controls of all old nonlinear birth curves, O0/O2."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_birth_curve_oracle import BirthOracle
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'birth-curve-oracle';RAW.mkdir(exist_ok=True)


def reference80(owner,history,index,t,tick):
    with localcontext() as ctx:
        ctx.prec=80;clock=D.from_float(t);a=history.anchor
        gamma=D.from_float(owner.gamma);F=D.from_float(.95);value=D.from_float(a.reference)
        delta=clock-D.from_float(a.time)
        for dx,age,S0 in owner.source_points(a,tick):
            dx,age,S0=map(D.from_float,(dx,age,S0))
            value+=dx*gamma*S0/F*delta/((age+delta).sqrt()+age.sqrt())
        for f in history.future[:index]:
            for dx,age,S0 in owner.frame_points(f,tick):
                value+=D.from_float(dx)*gamma*D.from_float(S0)/F*(clock-D.from_float(f.end)+D.from_float(age)).sqrt()
        f=history.future[index];elapsed=clock-D.from_float(f.begin)
        if elapsed>0:
            speed=(D.from_float(f.right)-D.from_float(f.left))/(D.from_float(f.end)-D.from_float(f.begin))
            for node,w in owner.nodes:
                tick();v=D.from_float((node+1)/2)
                frac=elapsed*(1-v*v)/(D.from_float(f.end)-D.from_float(f.begin))
                theta=D.from_float(f.theta0)+(D.from_float(f.theta1)-D.from_float(f.theta0))*frac
                S0=D.from_float(owner.seed.smax)*((D.from_float(.405)-theta)/D.from_float(owner.seed.range))**D.from_float(owner.seed.alpha)
                value+=D.from_float(w)*speed*elapsed*v*gamma*S0*elapsed.sqrt()*v/F
        return value


def child(opt):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(PREVIOUS/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    used,tick=model.reference.budget(20000);oracle=BirthOracle(model,old,.00390625,tick);rows=[]
    for i,curve in enumerate(oracle.curves):
        f=curve.frame
        for fraction in (0.,.125,.25,.5,.75,.875,1.):
            t=f.begin+(f.end-f.begin)*fraction;enclosure=curve.enclosure(t,tick)
            value=curve.value(t,tick);exact=reference80(model.reference,old.history,i,t,tick)
            assert enclosure.lo<=exact<=enclosure.hi,(i,t,enclosure.record(),str(exact))
            literal=model.reference.value(old.history,t,tick)
            assert abs(literal-value)<2e-15
            rows.append(dict(frame=i,time=t,reference80=str(exact),enclosure=enclosure.record(),rounded=value,
                direct_difference=value-literal,rounded_error=str(abs(D.from_float(value)-exact))))
    assert model.native(old)==payload
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],rows=rows,oracle=oracle.record(),
        all_direct80digit_values_enclosed=True,max_direct_float_difference=max(abs(r['direct_difference']) for r in rows),
        max_direct80digit_error=str(max(D(r['rounded_error']) for r in rows)),host_native_unchanged=True,
        source_native_sha256=sha(PREVIOUS/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_birth_curve_oracle.py')),
        scope='Every old original nonlinear birth frame on the same seventh checkpoint. Derived evaluation only; no flow/phase solve, new history law, native cache dependency or event admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','work','max_direct_float_difference','max_direct80digit_error')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
