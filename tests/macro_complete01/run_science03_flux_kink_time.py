"""Fixed-path split sqrt-time quadrature; every selected route<=20k/20s.

Whole path8 is one budgeted control; independent16panel controls are distinct
reference routes, never relabeled a single budgeted water proposal.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
import math
from science03_original_soil import Soil
from science03_source_age_history import SourceAgeOwner
from science03_integrated_reference_candidate import IntegratedReferenceCandidate,Candidate
from science03_flux_kink_control import KinkControl
from science03_common_contact import GAUSS
from audit_science03_active_reference_error import gauss
from run_science03_integrated_reference_candidate import AGE_RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'flux-kink-time';RAW.mkdir(exist_ok=True)
FAST=PREVIOUS.parent/'flux-kink-fast'
BOUNDED=PREVIOUS.parent/'flux-kink-bounded'


def child(opt,n,panel,wall_order=8,narrow=False,bounded=False):
    begin=time.monotonic();source=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    output=BOUNDED if bounded else (FAST if narrow else RAW);output.mkdir(exist_ok=True)
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    owner=SourceAgeOwner(soil,cal,source['source_identity']['anchor_sha256'])
    history=owner.restore((PREVIOUS/(opt+'-reference.bin')).read_bytes());point=Candidate(**dict(source['candidate'],history=history))
    used,tick=owner.budget(20000);model=IntegratedReferenceCandidate(owner)
    control=KinkControl(model,history,point,tick,GAUSS if wall_order==8 else gauss(wall_order),narrow=narrow,bounded_cut=bounded)
    event=control.time_event();cuts=(0.,math.sqrt(event['elapsed']),math.sqrt(point.time-history.anchor.time))
    panels=(0,1) if panel=='both' else (int(panel),)
    nodes=GAUSS if n==8 else gauss(n);result=[]
    for index in panels:
        lo,hi=cuts[index:index+2];J=0.;B=0.;trace=[]
        for node,w in nodes:
            u=(lo+hi)/2+(hi-lo)*node/2
            row=control.rate(history.anchor.time+u*u)
            weight=(hi-lo)*w*u
            J+=weight*row['flux'];B+=weight*row['boundary'];trace.append(dict(u=u,weight=weight,rate=row))
        result.append(dict(index=index,begin=history.anchor.time+lo*lo,end=history.anchor.time+hi*hi,
            integrated_exchange=J,integrated_boundary=B,trace=trace))
    J=sum(p['integrated_exchange'] for p in result);B=sum(p['integrated_boundary'] for p in result)
    record=dict(optimization=opt,time_order=n,wall_order=wall_order,narrow=narrow,bounded=bounded,panel=panel,seconds=time.monotonic()-begin,
        work=used[0],time_event=event,panels=result,integrated_exchange=J,integrated_boundary=B,
        source_candidate_sha256=sha(PREVIOUS/(opt+'-result.json')),source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_flux_kink_control.py')),
        scope='Fixed prescribed path flux reference only. Whole8route is counted as a whole;16panel routes are separate reference controls and do not claim a combined20kproposal.')
    if panel=='both':
        record.update(matrix_defect=point.matrix-history.anchor.matrix-B-J,
            macro_defect=point.macro-history.anchor.macro-.05*(point.time-history.anchor.time)+J)
    label=opt+'-'+str(n)+'-'+panel+('' if wall_order==8 else '-wall'+str(wall_order))
    (output/(label+'-result.json')).write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('optimization','time_order','panel','seconds','work','integrated_exchange','integrated_boundary')}))


if __name__=='__main__':
    if len(sys.argv)==6:child(sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),sys.argv[5]=='--narrow',sys.argv[5]=='--bounded')
    elif len(sys.argv)==5:child(sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
    elif len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),sys.argv[3])
    elif len(sys.argv)==2 and sys.argv[1]=='--bounded':
        BOUNDED.mkdir(exist_ok=True)
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,'8','both','2','--bounded'],capture_output=True,text=True,timeout=20)
            (BOUNDED/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
    elif len(sys.argv)==2 and sys.argv[1]=='--narrow':
        FAST.mkdir(exist_ok=True)
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,'8','both','2','--narrow'],capture_output=True,text=True,timeout=20)
            (FAST/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
    elif len(sys.argv)==2 and sys.argv[1]=='--wall-controls':
        for opt in ('O0','O2'):
            for wall_order in (2,4):
                t=time.monotonic();label=opt+'-8-both-wall'+str(wall_order)
                r=subprocess.run([sys.executable,'-B',__file__,opt,'8','both',str(wall_order)],capture_output=True,text=True,timeout=20)
                (RAW/(label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
    else:
        for opt in ('O0','O2'):
            for n,panel in ((8,'both'),(16,'0'),(16,'1')):
                t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),panel],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(n)+'-'+panel+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
