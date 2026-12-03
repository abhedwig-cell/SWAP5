"""Independent frozen-clock curves and conditional uniform concavity envelopes."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'history-prefix-capture';B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def rows(t,label):return [l.split()[1:] for l in t['stdout'].splitlines() if l.lstrip().startswith(label+' ')]
def curve(r,n):
    start=time.monotonic();record=r['runs'][str(n)];t=record['trial'];work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    assert t['returncode']==0 and t['seconds']<20
    owner=rows(t,'PREFIX_OWNER')[0];cfg=rows(t,'PREFIX_CONFIG')[0]
    frames=rows(t,'PREFIX_FRAME');inp=Path(t['argv'][1]);lines=inp.read_text().splitlines();nq=int(lines[1]);q=[tuple(map(B,l.split())) for l in lines[2:2+nq]]
    out=[]
    with localcontext() as c:
        c.prec=100;base,epoch,M,C,Tnative=map(B,owner);ts,tr,smax,alpha,height,diam,wall=map(B,cfg)
        gamma=4*wall/diam*(1-C/height).sqrt();normal=ts-tr;assert 0<C<height and M>0
        atoms=[];first=list(map(B,frames[0][3:]));seed=smax*((ts-first[2])/normal)**alpha
        atoms.append((gamma*seed*first[8]/M,base-epoch));pay()
        previous=None
        for f in frames:
            pay();t0,t1,th0,th1,c0,c1,l0,l1,w0,w1=map(B,f[3:]);assert c0==c1==C and l0==l1==0
            assert t1>t0 and (previous is None or t0>=previous);previous=t1;width=w1-w0;assert width>=0
            if not width:continue
            for x,w in q:
                pay();u=(x+1)/2;age=(t1-t0)*u*u;z=(ts-th0)+((ts-th1)-(ts-th0))*(1-u*u)
                assert z>0;amplitude=gamma*smax*(z/normal)**alpha*width*w*u/M;lag=base-t1+age
                assert amplitude>=0 and lag>0;atoms.append((amplitude,lag))
        assert base==B(1+3*2**-19) and len(atoms)==3*n+1
        queries=rows(t,'PREFIX_QUERY');assert len(queries)==33
        paid=int(rows(t,'PREFIX_BUILD')[0][2]);native_queries=[]
        for index,row in enumerate(queries):
            ident=int(row[0]);day,native,error,lower=map(B,row[1:5]);fee,total,status=map(int,row[5:8]);valid=row[8]
            assert ident==index and status==1 and valid=='T';paid+=fee;assert paid==total<=20000
            tau=day-base;value=derivative=D(0)
            for a,b in atoms:
                pay();root=(b+tau).sqrt();value+=a*root;derivative+=a/(2*root)
            assert abs(native-value)<=error+D('1e-75'),(n,index,native-value,error)
            if index==0:assert abs(value-Tnative)<=error+D('1e-75')
            out.append(dict(tau=str(tau),value=str(value),derivative=str(derivative)))
            native_queries.append(dict(day=str(day),value=str(native),error=str(error),cumulative_work=total))
        assert paid==int(rows(t,'PREFIX_READ_ONLY_PASS')[0][0])
    elapsed=time.monotonic()-start;assert elapsed<20
    return dict(steps=n,frame_count=len(frames),atom_count=len(atoms),input_sha256=record['input_sha256'],component_sha256=sha(Path(r['folder'])/str(n)/'component.bin'),
        independent_operations=work,native_paid_work=paid,seconds=elapsed,curve=out,native_queries=native_queries)
def tangent_gap_upper(x,y):
    # Each positive sqrt sum is concave. Endpoint secants are lower bounds;
    # the minimum of endpoint tangents is an upper bound on the whole cell.
    dt=D(x[1]['tau'])-D(x[0]['tau']);a,b=map(lambda q:D(q['value']),x);da,db=map(lambda q:D(q['derivative']),x)
    c,d=map(lambda q:D(q['value']),y)
    assert dt>0 and da>=db>=0
    pts=[D(0),dt]
    if da>db:
        cross=(b-a-db*dt)/(da-db);assert 0<=cross<=dt;pts.append(cross)
    return max(min(a+da*s,b+db*(s-dt))-(c+(d-c)*s/dt) for s in pts)
def difference(a,b):
    with localcontext() as c:
        c.prec=100;upper=D(0);lower=D(0);intervals=[]
        assert len(a['curve'])==len(b['curve'])==33
        for x,y in zip(a['curve'],b['curve']):
            assert x['tau']==y['tau'];lower=max(lower,abs(D(x['value'])-D(y['value'])))
        for i in range(32):
            x=a['curve'][i:i+2];y=b['curve'][i:i+2];gap=max(D(0),tangent_gap_upper(x,y),tangent_gap_upper(y,x))
            # Explicit Decimal evaluation guard; this is a conditional
            # mathematical enclosure, not a formal IEEE/libm certificate.
            pad=D('4e-75')+2*D(x[1]['tau'])*D('1e-70');gap+=pad;upper=max(upper,gap)
            intervals.append(dict(begin=x[0]['tau'],end=x[1]['tau'],absolute_difference_upper=str(gap)))
        assert upper>=lower
        return dict(from_steps=a['steps'],to_steps=b['steps'],sampled_supremum_lower=str(max(D(0),lower-D('2e-75'))),
            uniform_supremum_upper=str(upper),initial_reference_difference=str(abs(D(a['curve'][0]['value'])-D(b['curve'][0]['value']))),intervals=intervals)
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));assert r['all_native_roundtrips_exact'] and r['model_period_invocations']==0
        measures=[curve(r,n) for n in (16,32,64,128)];diff=[difference(a,b) for a,b in zip(measures,measures[1:])]
        profiles[opt]=dict(measures=measures,differences=diff)
    for key in ('differences',):assert profiles['O0'][key]==profiles['O2'][key]
    for a,b in zip(profiles['O0']['measures'],profiles['O2']['measures']):
        assert a['curve']==b['curve'] and a['native_queries']==b['native_queries'] and a['component_sha256']==b['component_sha256']
    result=dict(status='FOUR_COMMON_TIME_PREFIXES_FROZEN_CLOCK_FUNCTIONAL_UNIFORMLY_BOUNDED_O0_O2',profiles=profiles,
        mathematical_scope='Conditional fixed positive quadrature on actual constant-geometry native histories; positive sqrt-sum concavity yields secant/tangent envelopes between all33 shared time points. Decimal100 with explicit guards, not formal IEEE/libm/global coupled-ODE validation.',
        physical_scope='Only the immutable existing-history contribution is aged. No new wet births, moving geometry, matrix evolution or source max-law trajectory is simulated. This necessary future-clock functional is stronger than its single current common-reference moment but is not a full future-flux/history norm.',
        production_changed=False,model_period_invocations=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print([{k:v for k,v in x.items() if k!='intervals'} for x in profiles['O0']['differences']])
if __name__=='__main__':run()
