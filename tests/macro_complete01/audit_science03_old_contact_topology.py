"""Frozen-real proof of each finite old-wall envelope's time topology.

A shared deficit-coordinate interval tree covers [0,1] for both envelopes and
all old material nodes. This certifies the numerical root scan's topology, not
its integration error or the underlying material quadrature.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit
from audit_science03_old_contact_time import RAW as PREVIOUS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03 import sha

RAW=PREVIOUS.parent/'old-contact-topology';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();previous=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    body=json.loads((SOURCE/(opt+'-final.bin')).read_bytes()[40:]);old=body['state'];identity=body['identity']['reference']
    c=StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1).coefficients()
    a,ab=I(c[40]),I(c[41]);tau=I(previous['duration']);d0=I(.405-old['theta'])
    # Reconstruct the same frozen geometry coefficient using ordinary arithmetic.
    import math
    deficit=.405-old['theta'];hbar=-(1-c[41]/(c[40]*deficit)*math.log1p(c[40]*deficit/c[41]))/c[40]
    q=I(((.05+.001*(.5-hbar))*previous['duration']-.95*deficit)/.05)
    z0=I(old['macro']/.05);cal=identity['calibration'];alpha=decimal(cal['alpha']);normal=I(identity['normalized_range'])
    C=I(identity['gamma'])*cal['smax']/(2*normal**alpha);E0=I(.12*c[2]);beta=I(1-cal['factor'])*(d0/normal)**alpha
    used=0;visited=0;common={};cases=[]
    def tick():
        nonlocal used
        used+=1
        if used>20000:raise WorkLimit('Old topology source work cap')
    def hydraulic(y):
        if y not in common:
            tick();u=I(y);f=1-u;den=ab+a*d0*u;H=d0*u/den
            common[y]=(f,H,E0*(1-beta*u**alpha))
        return common[y]
    for envelope in previous['envelopes']:
        for index,point in enumerate(envelope['points']):
            tick();gap0=I(envelope['clock_at_fill'])-point['reference'];m=d0-I(envelope['clock_derivative'])*tau
            assert gap0.lo>0 and m.lo>0
            cases.append(dict(envelope=envelope['envelope'],index=index,point=point,gap0=gap0,m=m,cache={},segments=[]))
    def point(case,y):
        if y not in case['cache']:
            tick();f,H,E=hydraulic(y);p=case['point'];gap=case['gap0']+case['m']*y
            Phi=C*gap**alpha/(I(p['age'])+tau*f)**D('.5');length=z0+q*f+H-p['x']
            case['cache'][y]=(Phi,E,length,Phi-E*length)
        return case['cache'][y]
    queue=[(0.,1.,list(range(len(cases))))]
    while queue:
        lo,hi,indices=queue.pop();visited+=1
        if visited>256:raise WorkLimit('Old topology interval box cap')
        unresolved=[];u=I(lo,hi);den=ab+a*d0*u
        Hprime=d0*ab/(den*den);assert (Hprime-q).lo>0
        for k in indices:
            case=cases[k];pl,El,ll,gl=point(case,lo);ph,Eh,lh,gh=point(case,hi)
            bound=I(pl.lo,ph.hi)-I(Eh.lo,El.hi)*I(ll.lo,lh.hi)
            kind=None;proof=dict(value=bound.record())
            if bound.lo>0:kind='PHI'
            elif bound.hi<0:kind='DARCY'
            elif lo>0:
                tick();gap=case['gap0']+case['m']*u;age=I(case['point']['age'])+tau*(1-u)
                Phi=I(pl.lo,ph.hi);length=I(ll.lo,lh.hi);E=I(Eh.lo,El.hi)
                derivative=Phi*(alpha*case['m']/gap+tau/(2*age))-(-E0*beta*alpha*u**(alpha-1)*length+E*(Hprime-q))
                proof['derivative']=derivative.record()
                if derivative.hi<0:
                    if gl.lo>0 and gh.hi<0:kind='ONE_CROSSING'
                    elif gl.lo>0 and gh.lo>0:kind='PHI'
                    elif gl.hi<0 and gh.hi<0:kind='DARCY'
            if kind is None:unresolved.append(k)
            else:case['segments'].append(dict(left=lo,right=hi,kind=kind,proof=proof))
        if unresolved:
            mid=(lo+hi)/2
            if mid==lo or mid==hi:raise WorkLimit('Old topology unresolved endpoint')
            queue.append((mid,hi,unresolved));queue.append((lo,mid,unresolved))
    rows=[]
    for case in cases:
        segments=sorted(case['segments'],key=lambda x:x['left']);end=0.;root=False
        for segment in segments:
            assert segment['left']==end;end=segment['right']
            if segment['kind']=='ONE_CROSSING':assert not root;root=True
            elif segment['kind']=='PHI':assert not root
            else:assert root
        assert end==1. and root
        H=-case['point']['cut_head'];cut=H*c[41]/(1-c[40]*H)/deficit
        assert any(s['kind']=='ONE_CROSSING' and s['left']<=cut<=s['right'] for s in segments)
        rows.append(dict(envelope=case['envelope'],index=case['index'],segments=segments))
    result=dict(optimization=opt,status='ALL_FINITE_OLD_ENVELOPE_TIME_TOPOLOGIES_CERTIFIED',seconds=time.monotonic()-begin,
        work=used,interval_boxes=visited,cases=len(cases),rows=rows,input_sha256=sha(PREVIOUS/(opt+'-result.json')),
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        scope='Outward Decimal frozen-real interval proof for the recorded floating envelope coefficients and finite material nodes. Each full deficit path has exactly one Phi-to-Darcy crossing. No IEEE, quadrature, continuous-material or complete event admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','interval_boxes','cases')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
