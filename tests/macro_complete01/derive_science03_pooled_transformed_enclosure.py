"""Same analytic enclosure after exact beta(4,4) material substitution.

This is a selected independent contract probe, not native cost/admission.
Proof and new oracle evaluations retain the same one20000/20s profile cap.
"""
import heapq,json,sys,time
from pathlib import Path
import mpmath as mp
from derive_science03_pooled_outer_enclosure import Enclosure,Disc,Unsupported,RAW
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
OUTPUT=PREVIOUS.parent/'pooled-transform-contract';OUTPUT.mkdir(exist_ok=True)
def small(v):return v**4*(35+v*(-84+v*(70-20*v)))
def height(U,lo,hi):
    v=U if U.c<=mp.mpf('.5') else 1-U
    S=v*v*v*v*(35+v*(-84+v*(70-20*v)))
    return lo+(hi-lo)*S if U.c<=mp.mpf('.5') else hi-(hi-lo)*S
def jacobian(U,lo,hi,H):
    v=1-U
    return 140*U*U*U*v*v*v*((hi-lo)/H)
def material_mass(a,b,lo,hi,H):
    if b<=mp.mpf('.5'):fraction=small(b)-small(a)
    elif a>=mp.mpf('.5'):fraction=small(1-a)-small(1-b)
    else:fraction=1-small(a)-small(1-b)
    return (hi-lo)/H*fraction
def run(kind='end'):
    mp.mp.dps=50
    owner=RAW/'O0-result.json';native=json.loads(owner.read_text());o=Enclosure(native['runs']['calibrated-8']['stdout'])
    q=mp.mpf(4)
    if kind=='birth':
        # Actual declared material coordinate, actual binary64 endpoint inputs.
        _,q,events,wet=o.point(1,mp.mpf(float(.1)),q)
        assert wet and events==2
    else:assert kind=='end'
    o.pay();x,w=mp.gauss_quadrature(14,'legendre')
    H=o.cfg[4];sm=o.cfg[2];diam=o.cfg[5];M=o.cfg[8];rho=mp.mpf(4);serial=0;heap=[];attempts=0
    def panel(d,lo,hi,a,b,depth,template):
        nonlocal serial,attempts
        o.pay();attempts+=1;mid=(a+b)/2;width=b-a
        upper=len(o.groups)*sm*4*o.cfg[6+d]/diam*H/M*mp.sqrt(q-o.groups[0][0]['t0'])
        mass=material_mass(a,b,lo,hi,H);value=upper*mass/2;error=value;method='positive_range'
        try:
            U=Disc(mid,width/4*(rho+1/rho));Z=height(U,lo,hi)
            bound=o.modulus(d,Z.c,Z.r,q,template)*jacobian(U,lo,hi,H).upper()
            spatial=4*width*bound*rho**(-28)/(1-1/rho)
            sampled=mp.fsum(weight*o.point(d,height(Disc(mid+width*node/2),lo,hi).c,q)[0]*
                jacobian(Disc(mid+width*node/2),lo,hi,H).c for node,weight in zip(x,w))*width/2
            spatial+=mp.mpf('1e-35')*(mass+width*bound)
            if spatial<error:value=sampled;error=spatial;method='analytic_gauss'
        except Unsupported:pass
        serial+=1
        return (-error,serial,dict(domain=d,lo=lo,hi=hi,left=a,right=b,depth=depth,value=value,error=error,method=method,template=template))
    failure=None
    try:
        for d in range(2):
            knots=o.knots(d,q)
            for lo,hi in zip(knots,knots[1:]):
                template=o.templates(d,(lo+hi)/2,q);heapq.heappush(heap,panel(d,lo,hi,mp.mpf(0),mp.mpf(1),0,template))
        while True:
            value=sum(p[2]['value'] for p in heap);error=-sum(p[0] for p in heap)
            rounding=abs(value-mp.mpf(float(value)))
            if error+rounding<=mp.mpf(float(2e-15)):break
            if len(heap)>=256:raise RuntimeError('panel limit')
            _,_,p=heapq.heappop(heap)
            if p['depth']>=64:raise RuntimeError('depth limit')
            mid=(p['left']+p['right'])/2
            children=[panel(p['domain'],p['lo'],p['hi'],a,b,p['depth']+1,p['template']) for a,b in ((p['left'],mid),(mid,p['right']))]
            for child in children:heapq.heappush(heap,child)
    except RuntimeError as e:failure=str(e)
    if failure:
        result=dict(status='REFUSED',reason=failure,work=o.work,panels=len(heap),attempts=attempts,seconds=time.monotonic()-o.started,
            unaccepted_error_bound=str(-sum(p[0] for p in heap)),range_panels=sum(p[2]['method']=='positive_range' for p in heap),
            largest_error_panels=[{key:str(p[key]) for key in ('domain','lo','hi','left','right','depth','error','method')}
                for _,_,p in sorted(heap)[:8]])
    else:
        proof_work=o.work;value=mp.mpf(float(value));error+=rounding
        truth,estimate=o.full(q)
        assert abs(value-truth)<=error
        result=dict(status='SELECTED_TRANSFORMED_ANALYTIC_ENCLOSURE_PASS',query=str(q),proof_work=proof_work,verification_work=o.work-proof_work,
            work=o.work,panels=len(heap),attempts=attempts,seconds=time.monotonic()-o.started,value=str(value),allowance=str(error),
            independent_error=str(abs(value-truth)),oracle_estimated_error=str(estimate),range_tails=sum(p[2]['method']=='positive_range' for p in heap),
            maximum_depth=max(p[2]['depth'] for p in heap))
    result.update(kind=kind,script_sha256=sha(__file__),native_record_sha256=sha(owner),gauss_points=14,rho=str(rho),
        method='Exact positive beta(4,4) substitution; composition-disc norm includes Jacobian; endpoint range uses exact transformed material width.',
        arithmetic='Conditional high-precision analytic/ideal-Gauss guards, not formal interval/IEEE proof or native implementation.',
        native_cost_qualified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    number=1
    while (OUTPUT/f'{kind}-{number:03d}.json').exists():number+=1
    (OUTPUT/f'{kind}-{number:03d}.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUTPUT/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes())
    print(json.dumps(result,indent=2))
if __name__=='__main__':run(*sys.argv[1:])
