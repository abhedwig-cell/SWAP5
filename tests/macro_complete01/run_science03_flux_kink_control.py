"""One fixed path, split wall8/16 and the retained initial contact-age layer."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_source_age_history import SourceAgeOwner
from science03_integrated_reference_candidate import IntegratedReferenceCandidate,Candidate
from science03_flux_kink_control import KinkControl
from science03_common_contact import GAUSS
from audit_science03_active_reference_error import gauss
from run_science03_integrated_reference_candidate import AGE_RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'flux-kink-control';RAW.mkdir(exist_ok=True)


def child(opt,n):
    begin=time.monotonic()
    source=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    owner=SourceAgeOwner(soil,cal,source['source_identity']['anchor_sha256'])
    history=owner.restore((PREVIOUS/(opt+'-reference.bin')).read_bytes())
    data=source['candidate'];point=Candidate(**dict(data,history=history))
    used,tick=owner.budget(20000);model=IntegratedReferenceCandidate(owner)
    control=KinkControl(model,history,point,tick,GAUSS if n==8 else gauss(n))
    time_event=control.time_event()
    fractions=sorted(set([(x+1)/2 for x,w in GAUSS]+[1/4096,1/1024]))
    rows=[control.rate(history.anchor.time+(point.time-history.anchor.time)*f) for f in fractions]
    result=dict(optimization=opt,order=n,seconds=time.monotonic()-begin,work=used[0],premises=control.premises,time_event=time_event,
        rows=rows,fractions=fractions,source_candidate_sha256=sha(PREVIOUS/(opt+'-result.json')),
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_flux_kink_control.py')),
        scope='Fixed path wall-flux control with original common history; not a new accepted water candidate. Numerical crossover roots and observed8/16quadrature stability are not rigorous quadrature error bounds.')
    (RAW/(opt+'-'+str(n)+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,order=n,seconds=result['seconds'],work=used[0],
        old_crossovers=sum(r['kind']=='CROSSOVER' for row in rows for r in row['old']),new_crossovers=sum(row['new']['kind']=='CROSSOVER' for row in rows))))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            for n in (8,16):
                t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(n)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
