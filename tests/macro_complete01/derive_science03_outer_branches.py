"""Bound the real max-branch partition without assuming a unique crossing.

Positive source chronology makes T(q)-T(q-R^2) monotone in R. Growing
front geometry makes the positive Darcy head and 2R head monotone too.
Endpoint bounds therefore enclose each whole real interval. Uncertain
intervals retain an explicit positive integral error; no averaged clock.
"""
import json,time,heapq
from pathlib import Path
import mpmath as mp
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from science03_hyperbolic_window_context import HyperbolicWindow,m
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'outer-profile-discriminator'
def run():
    mp.mp.dps=60;started=time.monotonic();RAW.mkdir(exist_ok=True)
    i=1
    while (RAW/f'branches-{i:03d}.json').exists():i+=1
    out=RAW/f'branches-{i:03d}.json'
    native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=parse(input.read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout']
    context=HyperbolicWindow(input.read_bytes(),text);o=context.o;ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg
    t0,t1,domains=context.raw[-1];span=m(t1-t0);q=m(t1)
    entry=[]
    for A,B,C,D in domains:entry.append(m(t0) if A>=0 else m(t0-(t1-t0)*A/B))
    rootmax=[mp.sqrt(q-e) for e in entry];assert 0<rootmax[1]<rootmax[0]
    # The binary64 native constitutive inputs, with an independent high-
    # precision calculation thereafter. This fixture has no solved heads.
    current_theta=mp.mpf(data['frames'][-2]['time'][3]);deficit=ts-current_theta;moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-(deficit/(ts-tr))**alpha)
    gamma=mp.sqrt(1-mp.fsum(mp.mpf(x) for x in data['capacity'][:2])/H)
    wall=[4*p1/diam*gamma,4*p2/diam*gamma];bulk=[8*mp.mpf(float(.15))*p/diam**2*moisture for p in (p1,p2)]
    heads=[]
    for d in range(2):
        rem=sum(data['water'][d::2]);gwl=0.
        for j in (1,0):
            c=data['capacity'][2*j+d]
            if rem>=c:rem-=c;gwl+=1.
            else:gwl+=rem/c;break
        heads.append(mp.mpf(gwl-1))
    # Explicit physical source setup: four original cell/domain views,
    # two theta-node views, four current coefficient reads, two hydraulic
    # domain views. All charged before the first branch request.
    for _ in range(12):o.pay()
    cache={};observations=[];completed=[];pending=[];serial=0;failure=None
    margin=mp.mpf('1e-30');target=mp.mpf('1e-17')
    def endpoint(R):
        o.pay();key=R._mpf_
        if key in cache:return cache[key]
        before=o.work;born=q-R*R
        if R==0:o.pay();v,e=mp.mpf(0),mp.mpf(0)
        else:
            born=q-R*R
            for d in range(2):
                if R==rootmax[d]:born=entry[d]
            v,e=context.evaluate(born)
        o.pay();cache[key]=(v,e);observations.append(dict(root=str(R),birth=str(born),reference=str(v),reference_error=str(e),fresh_work=o.work-before));return v,e
    def phi_bounds(R):
        v,e=endpoint(R)
        # Shared wall coefficients equal here; retain domain distinction.
        return [(w*sm*((deficit+v-e)/(ts-tr))**alpha-margin,w*sm*((deficit+v+e)/(ts-tr))**alpha+margin) for w in wall]
    def darcy_value(d,R):
        o.pay();A,B,C,D=map(m,domains[d]);born=q-R*R;f=(born-m(t0))/span;z=H*(A+f*B)/(C+f*D)
        return 2*R*bulk[d]*100*(heads[d]-z-mp.mpf(float(-.2)))
    def make(d,a,b,depth):
        nonlocal serial
        o.pay();pa=phi_bounds(a)[d];pb=phi_bounds(b)[d];da=darcy_value(d,a);db=darcy_value(d,b)
        assert da>=-margin and db>=da-margin and pb[1]>=pa[0]
        kind='phi' if pa[0]>db+margin else 'darcy' if da-margin>pb[1] else 'unresolved'
        A,B,C,D=map(m,domains[d]);Ca=C+(q-a*a-m(t0))/span*D;Cb=C+(q-b*b-m(t0))/span*D
        Fmax=(B*C-A*D)/(span*min(Ca,Cb)**2)
        # On unresolved pieces choose phi; the missing positive max excess
        # is at most width*Fmax*max(0,D_hi-phi_lo)*H.
        excess=(b-a)*H*Fmax*max(0,db+margin-pa[0])+margin*(b-a)
        r=dict(domain=d+1,left=str(a),right=str(b),depth=depth,kind=kind,
            phi_lower=str(pa[0]),phi_upper=str(pb[1]),darcy_lower=str(da-margin),darcy_upper=str(db+margin),max_excess_bound=str(excess))
        serial+=1
        return (-excess,serial,r)
    def persist(status):
        r=dict(status=status,reason=failure,work=o.work,seconds=time.monotonic()-started,target=str(target),margin=str(margin),
            completed=completed,pending=[t[2] for t in pending],cache_entries=len(cache),observations=observations,
            input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),
            context_source_sha256=sha(Path(__file__).with_name('science03_hyperbolic_window_context.py')),
            global_maximum_crossing_count_proven=False,complete_flux_quadrature_qualified=False,
            original_periods_launched=0,production_changed=False,full_macro_goal_achieved=False)
        out.write_text(json.dumps(r,indent=2)+'\n');return r
    persist('PREPARED')
    try:
        for d in range(2):heapq.heappush(pending,make(d,mp.mpf(0),rootmax[d],0))
        while pending:
            if len(pending)+len(completed)>256:raise RuntimeError('panel limit')
            # Completed branch regions have no max-selection uncertainty.
            for t in list(pending):
                if t[2]['kind']!='unresolved':pending.remove(t);completed.append(t[2])
            heapq.heapify(pending)
            if sum(-t[0] for t in pending)<=target:break
            _,_,r=heapq.heappop(pending)
            if r['depth']>=64:raise RuntimeError('depth limit')
            a,b=mp.mpf(r['left']),mp.mpf(r['right']);mid=(a+b)/2
            for lo,hi in ((a,mid),(mid,b)):heapq.heappush(pending,make(r['domain']-1,lo,hi,r['depth']+1))
            persist('RUNNING')
        result=persist('SELECTED_K100_MAX_PARTITION_POSITIVE_EXCESS_BOUND_PASS')
        result['total_max_excess_bound']=str(sum(-t[0] for t in pending))
        assert o.work<=20000 and result['seconds']<20
        out.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({k:result[k] for k in ('status','work','seconds','cache_entries','total_max_excess_bound')}))
    except RuntimeError as exc:
        failure=str(exc);result=persist('REFUSED');print(json.dumps({k:result[k] for k in ('status','reason','work','seconds')}))
    (RAW/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes())
if __name__=='__main__':run()
