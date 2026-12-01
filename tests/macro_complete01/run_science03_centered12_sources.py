"""Independent finite-sum and real128 checks of current-time source preparation."""
from dataclasses import asdict
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_prepared_history import PreparedHistoryWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from science03_split_time_water import Centered12Sources as RecenteredSources
from science03_committed_sources import CommittedSourceOwner
from run_science03_prepared_retention_gate import RAW as PREVIOUS
from run_science03_continuing_water import RAW as ANCHOR
from run_science03_committed_sources import RAW as REFERENCE
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'centered12-sources';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    anchor_hash=json.loads((ANCHOR/(opt+'-result.json')).read_text())['anchor_sha256']
    water=PreparedHistoryWater(Soil(native,1),cal,anchor_hash);state=water.restore((PREVIOUS/(opt+'-sixth.bin')).read_bytes())
    owner=CommittedSourceOwner(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,anchor_hash);used,tick=owner.budget(20000)
    end=.53515625;curve=RecenteredSources(owner,state,end,tick)
    times=[state.time+(end-state.time)*i/96 for i in range(97)];rows=[]
    for t in times:
        enclosure=curve.enclosure(owner,state.history,t,tick)
        with localcontext() as ctx:
            ctx.prec=80;clock=D.from_float(t);exact=D.from_float(state.history.anchor.reference)
            for point in curve.points:
                tick();dx,age,S0=[D.from_float(point[k]) for k in ('dx','age','S0')]
                coefficient=dx*D.from_float(owner.gamma)*S0/D.from_float(.95)
                if point['kind']=='prefix':
                    delta=clock-D.from_float(state.history.anchor.time)
                    exact+=coefficient*delta/((age+delta).sqrt()+age.sqrt())
                else:exact+=coefficient*(clock-D.from_float(point['end'])+age).sqrt()
        assert enclosure.lo<=exact<=enclosure.hi,(t,exact,enclosure.record())
        value=curve.value(owner,state.history,t,tick)
        rows.append(dict(time=t,reference=str(exact),rounded=value,enclosure=enclosure.record(),rounded_difference=str(abs(D.from_float(value)-exact))))
    ref_times=times[::8];h=state.history;a=h.anchor
    inputs=[(a.time,a.reference,.95,owner.gamma,owner.seed.smax,owner.seed.alpha,owner.seed.range,.405),
        (len(a.cohorts),len(h.future),len(owner.source_nodes),len(owner.nodes),len(ref_times))]
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    inputs+=[tuple(asdict(frame)[k] for k in keys) for frame in a.cohorts]
    inputs+=[(f.begin,f.end,f.theta0,f.theta1,f.left,f.right) for f in h.future]
    inputs+=list(owner.source_nodes)+list(owner.nodes)+[(t,) for t in ref_times]
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    input_path=RAW/(opt+'-input.txt');input_path.write_text('\n'.join(' '.join(number(x) for x in row) for row in inputs)+'\n')
    receipt=json.loads((REFERENCE/(opt+'-build.json')).read_text());assert sha(receipt['executable'])==receipt['executable_sha256']
    r=subprocess.run([receipt['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    observed=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,build_receipt=receipt)
    (RAW/(opt+'-reference.json')).write_text(json.dumps(observed,indent=2)+'\n');assert r.returncode==0,observed
    values=[list(map(float,row.split())) for row in r.stdout.splitlines()]
    assert len(values)==len(ref_times) and max(v[-1] for v in values)<=20000
    difference=max(abs(curve.value(owner,h,t,tick)-v[1]) for t,v in zip(ref_times,values));assert difference<2e-15
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],preparation=curve.record(),
        all_direct80digit_values_enclosed=True,queries=len(times),rows=rows,
        max_direct80digit_rounded_difference=str(max(D(row['rounded_difference']) for row in rows)),
        real128_queries=len(ref_times),real128_max_difference=difference,real128_values=values,
        source_native_sha256=sha(PREVIOUS/(opt+'-sixth.bin')),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_split_time_water.py')),
        scope='Whole completed source finite sum after the sixth committed frame, prepared around current time. No water step, current-new-source omission or past birth-map replacement admitted.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','work','max_direct80digit_rounded_difference','real128_max_difference')}));print(json.dumps(curve.record()))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
