"""Certify all new-age branch topologies of the derived local clock bounds.

One shared square-root-age coordinate tree covers every case and both bounds.
The original clock is enclosed, never replaced or committed by these curves.
"""
import bisect
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit
from audit_science03_local_clock_envelopes import RAW as PREVIOUS
from run_science03_split_time_water import RAW as SOURCE
from run_science03 import sha

RAW=PREVIOUS.parent/'local-clock-topology';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    body=json.loads((SOURCE/(opt+'-final.bin')).read_bytes()[40:]);identity=body['identity']['reference']
    alpha=decimal(identity['calibration']['alpha']);C=I(identity['gamma'])*identity['calibration']['smax']/(2*I(identity['normalized_range'])**alpha)
    tau=I(case['duration']);grid=[decimal(f) for f in case['clock_profile']['grid']]
    coefficients=case['clock_profile']['directed_coefficients'];prefix={};used=0;visited=0
    def tick():
        nonlocal used
        used+=1
        if used>20000:raise WorkLimit('Local-clock topology work cap')
    for label,values in coefficients.items():
        result=[I(0)]
        for left,right,L in zip(grid,grid[1:],values):
            tick();result.append(result[-1]+tau*(I(right)-left)*L)
        prefix[label]=result
    primitive_cache={}
    def primitive(label,z):
        key=(label,z)
        if key not in primitive_cache:
            assert 0<=z<=1
            k=min(len(grid)-2,bisect.bisect_right(grid,z)-1)
            tick();tick();primitive_cache[key]=prefix[label][k]+tau*(I(z)-grid[k])*coefficients[label][k]
        return primitive_cache[key]
    cases=[]
    for row in case['rows']:
        tick();cases.append(dict(row=row,cache={},segments=[]))
    def point(item,v):
        if v not in item['cache']:
            tick();r=item['row'];birth=I(r['fraction'])*(1-I(v)*v)
            birth=I(max(D(0),birth.lo),min(decimal(r['fraction']),birth.hi))
            lower=primitive(r['envelope'],birth.lo);upper=primitive(r['envelope'],birth.hi)
            difference=primitive(r['envelope'],decimal(r['fraction']))-I(lower.lo,upper.hi)
            gap=I(r['deficit'])+difference
            Phi=C*gap**alpha;maximum=(tau*r['fraction'])**D('.5')
            Darcy=maximum*v*r['E']*(-r['head']+I(r['speed'])*tau*r['fraction']*v*v)
            item['cache'][v]=(gap,Phi,Darcy,Phi-Darcy)
        return item['cache'][v]
    queue=[(0.,1.,list(range(len(cases))))]
    while queue:
        left,right,indices=queue.pop();visited+=1
        if visited>256:raise WorkLimit('Local-clock topology interval box cap')
        unresolved=[];u=I(left,right)
        for k in indices:
            item=cases[k];r=item['row'];gapl,pl,dl,gl=point(item,left);gapr,pr,dr,gr=point(item,right)
            bound=I(pl.lo,pr.hi)-I(dl.lo,dr.hi);kind=None;proof=dict(value=bound.record())
            if bound.lo>0:kind='PHI'
            elif bound.hi<0:kind='DARCY'
            else:
                tick();birth=I(r['fraction'])*(1-u*u)
                birth=I(max(D(0),birth.lo),min(decimal(r['fraction']),birth.hi))
                first=max(0,bisect.bisect_right(grid,birth.lo)-1);last=min(len(grid)-2,bisect.bisect_left(grid,birth.hi))
                values=[]
                for j in range(first,last+1):tick();values.append(coefficients[r['envelope']][j])
                L=I(min(values),max(values));gap=I(gapl.lo,gapr.hi);elapsed=tau*r['fraction']
                derivative=C*alpha*gap**(alpha-1)*2*elapsed*u*L-(elapsed**D('.5'))*r['E']*(-r['head']+3*I(r['speed'])*elapsed*u*u)
                proof['derivative']=derivative.record()
                if derivative.hi<0 or derivative.lo>0:
                    if gl.lo>0 and gr.lo>0:kind='PHI'
                    elif gl.hi<0 and gr.hi<0:kind='DARCY'
                    elif derivative.hi<0 and gl.lo>0 and gr.hi<0:kind='CROSSING_DOWN'
                    elif derivative.lo>0 and gl.hi<0 and gr.lo>0:kind='CROSSING_UP'
            if kind is None:unresolved.append(k)
            else:item['segments'].append(dict(left=left,right=right,kind=kind,proof=proof))
        if unresolved:
            mid=(left+right)/2
            if mid==left or mid==right:raise WorkLimit('Unresolved local-clock topology endpoint')
            queue.append((mid,right,unresolved));queue.append((left,mid,unresolved))
    rows=[]
    for item in cases:
        r=item['row'];segments=sorted(item['segments'],key=lambda x:x['left']);end=0.;state='PHI';count=0
        for s in segments:
            assert s['left']==end;end=s['right']
            if s['kind']=='CROSSING_DOWN':assert state=='PHI';state='DARCY';count+=1
            elif s['kind']=='CROSSING_UP':assert state=='DARCY';state='PHI';count+=1
            else:assert s['kind']==state
        assert end==1.
        expected=sum(a['kind']!=b['kind'] for a,b in zip(r['parts'],r['parts'][1:]))
        assert count==expected
        rows.append(dict(index=r['index'],envelope=r['envelope'],crossings=count,segments=segments))
    result=dict(optimization=opt,status='ALL_LOCAL_CLOCK_BOUND_CONTACT_TOPOLOGIES_CERTIFIED',seconds=time.monotonic()-begin,
        work=used,interval_boxes=visited,cases=len(cases),rows=rows,input_sha256=sha(PREVIOUS/(opt+'-result.json')),
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        scope='Outward Decimal frozen-real complete interval partition of both recorded derived clock bounds at16fixed time points. Piecewise primitive and derivative bounds include all crossed profile blocks. This certifies contact topology, not quadrature, IEEE or a whole fill state.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','interval_boxes','cases')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
