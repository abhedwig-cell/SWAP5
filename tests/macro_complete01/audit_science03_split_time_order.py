"""Isolate the temporal rule with a Darcy-only negative control and native RK4.

This never substitutes for the full source-history operator or its admission.
"""
from types import SimpleNamespace
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_native_interval import I,V
from science03_flux_kink_control import ridders
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'split-time-order-control';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    initial=model.restore((PREVIOUS/(opt+'-initial.bin')).read_bytes());used,tick=model.reference.budget(20000)
    end=.53515625;total=end-initial.time;implicit=[];explicit=[]
    for count in (1,2,4,8):
        s=SimpleNamespace(**{k:getattr(initial,k) for k in ('time','head','theta','matrix','macro','boundary')})
        for i in range(1,count+1):
            target=initial.time+total*i/count;dt=target-s.time
            maximum=s.theta+dt*(.05+.001*(.5-s.head))/.95
            upper=model.hydraulics.inverse_dual(V(I(maximum)),tick).v.hi
            head,_=ridders(lambda h:-model.basis(s,target,h,tick)[0],s.head,float(upper))
            residual,base=model.basis(s,target,head,tick)
            assert abs(residual)<=2e-15
            s=SimpleNamespace(time=target,head=head,theta=base['theta'],matrix=base['matrix'],macro=base['macro'],boundary=s.boundary+base['boundary'])
        implicit.append(dict(steps=count,state=vars(s)))
    def derivative(y):
        theta,stock,boundary=y;h,k=model.inverse(theta,tick);z=stock/.05
        E=.12*k*(1-(1-model.reference.seed.calibration['factor'])*((.405-theta)/model.reference.seed.range)**model.reference.seed.alpha)
        J=E*(z*z/2-h*z);B=.001*(.5-h)
        return ((B+J)/.95,.05-J,B)
    for count in (256,512):
        y=(initial.theta,initial.macro,initial.boundary);dt=total/count
        for _ in range(count):
            k1=derivative(y);k2=derivative(tuple(a+dt*b/2 for a,b in zip(y,k1)))
            k3=derivative(tuple(a+dt*b/2 for a,b in zip(y,k2)));k4=derivative(tuple(a+dt*b for a,b in zip(y,k3)))
            y=tuple(a+dt*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(y,k1,k2,k3,k4))
        head,_=model.inverse(y[0],tick)
        explicit.append(dict(steps=count,state=dict(theta=y[0],matrix=.95*y[0],macro=y[1],boundary=y[2],head=head)))
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],Darcy_AVF=implicit,Darcy_RK4=explicit,
        source_native_sha256=sha(PREVIOUS/(opt+'-initial.bin')),source_sha256=sha(Path(__file__)),
        scope='No absorption in this diagnostic negative control. Same native hydraulic/geometry/boundary data. Independent RK4 vs implicit average-vector-field time rule only; cannot establish full source-history equivalence or field convergence.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    reference=explicit[-1]['state']['matrix']
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],work=used[0],matrix_errors=[a['state']['matrix']-reference for a in implicit],RK4_change=explicit[-1]['state']['matrix']-explicit[0]['state']['matrix'])))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
