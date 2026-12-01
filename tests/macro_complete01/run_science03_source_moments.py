"""Bounded-history preparation checked against a direct80digit finite sum."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_committed_sources import CommittedSourceOwner
from science03_source_moments import SourceMoments
from science03_cut_aware_water import CutAwareWater
from run_science03_cut_aware_water import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'source-moments';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    anchor_hash=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['anchor_sha256']
    water=CutAwareWater(Soil(native,1),cal,anchor_hash);state=water.restore((PREVIOUS/(opt+'-final.bin')).read_bytes())
    owner=CommittedSourceOwner(Soil(native,1),cal,anchor_hash);used,tick=owner.budget(20000)
    end=.515625;curve=SourceMoments(owner,state.history,end,tick)
    fractions=[i/128 for i in range(129)]
    times=sorted(set([state.history.anchor.time+(end-state.history.anchor.time)*f for f in fractions]+
        [state.time+v for v in (-1e-4,-1e-7,-1e-10,-1e-13,1e-13,1e-10,1e-7,1e-4)]))
    results=[]
    for t in times:
        enclosure=curve.enclosure(owner,state.history,t,tick)
        with localcontext() as ctx:
            ctx.prec=80;elapsed=D.from_float(t)-D.from_float(state.history.anchor.time);exact=D.from_float(state.history.anchor.reference)
            for dx,age,S0 in curve.points:
                tick();a=D.from_float(age)
                coefficient=D.from_float(dx)*D.from_float(owner.gamma)*D.from_float(S0)/D.from_float(.95)
                exact+=coefficient*elapsed/((a+elapsed).sqrt()+a.sqrt())
        assert enclosure.lo<=exact<=enclosure.hi,(t,exact,enclosure.record())
        value=curve.value(owner,state.history,t,tick)
        results.append(dict(time=t,reference=str(exact),enclosure=enclosure.record(),rounded=value,
            rounded_difference=str(abs(D.from_float(value)-exact))))
    record=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],preparation=curve.record(),
        all_direct80digit_values_enclosed=True,queries=len(times),rows=results,
        max_rounded_difference=str(max(D(r['rounded_difference']) for r in results)),
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_source_moments.py')),
        scope='Immutable prefix source finite sum only. Uniform binomial tail bound covers prepared range; finite-sum verification includes coefficient preparation and direct reference work. No water step/whole history compression claim.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('optimization','seconds','work','queries','max_rounded_difference')}));print(json.dumps(curve.record()))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
