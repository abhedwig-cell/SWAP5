"""Selected complete factored beta(4,4) enclosure, independent of native code.

Exact Fraction divisibility selects factors; no epsilon grants a root. One
20000-work/20s counter includes preparation, failed proofs and verification.
"""
import heapq,json,sys,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from derive_science03_pooled_root_factors import TimeMap,constant,polynomial,evaluate,factor,m
from derive_science03_pooled_outer_enclosure import Enclosure,Disc,Unsupported,RAW
from derive_science03_pooled_transformed_enclosure import height,jacobian,material_mass
from audit_science03_pooled_stock_native import parse
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
OUTPUT=PREVIOUS.parent/'pooled-factored-enclosure'

def run(kind='end',work_limit=20000,panel_limit=256):
    mp.mp.dps=50
    work_limit=int(work_limit);panel_limit=int(panel_limit)
    assert 1<=work_limit<=20000 and 1<=panel_limit<=256
    owner=RAW/'O0-result.json';native=json.loads(owner.read_text())
    o=Enclosure(native['runs']['calibrated-8']['stdout'],work_limit)
    publication=PREVIOUS.parent/'pooled-reference-publication/O0-result.json'
    source=Path(json.loads(publication.read_text())['input']);data=parse(source.read_bytes())
    assert len(data['frames'])==len(o.frames)
    for physical,observed in zip(data['frames'],o.frames):
        assert list(map(mp.mpf,physical['time']))==[observed[k] for k in ('t0','t1','th0','th1')]
        for field,key in (('capacity_begin','c0'),('capacity_end','c1'),('water_begin','w0'),('water_end','w1')):
            assert list(map(mp.mpf,physical[field]))==observed[key]
    raw=[]
    for i in range(0,len(data['frames']),2):
        o.pay();group=data['frames'][i:i+2]
        t0,t1=map(F.from_float,group[0]['time'][:2]);domains=[]
        for d in range(2):
            o.pay()
            A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
            end=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
            C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C
            B=end-A;span=t1-t0
            domains.append((A,B,C,D,TimeMap(t0*B-span*A,-t0*D+span*C,B,-D)))
        raw.append((t0,t1,domains))
    assert kind in ('end','birth')
    query=F(4) if kind=='end' else raw[-1][2][1][-1].at(F.from_float(.1))
    q=m(query);H=o.cfg[4];sm=o.cfg[2];diam=o.cfg[5];M=o.cfg[8]
    o.pay();nodes,weights=mp.gauss_quadrature(14,'legendre')
    heap=[];serial=0;attempts=0;rho=mp.mpf(4);factors=0;constant_panels=0

    def templates(d,lo,hi):
        mid=(lo+hi)/2;last=None;birth=None;out=[]
        for g,(t0,t1,domains) in enumerate(raw):
            o.pay()
            if t0>=query:break
            A,B,C,D,root=domains[d];f=(min(query,t1)-t0)/(t1-t0)
            g0=A-mid*C;g1=g0+f*(B-mid*D)
            if max(g0,g1)<=0:continue
            start=constant(t0) if g0>0 else root
            stop=constant(min(query,t1)) if g1>0 else root
            if stop.at(mid)<=start.at(mid):continue
            if last is None or start.at(mid)!=last:birth=(g,start)
            out.append((g,start,stop,birth));last=stop.at(mid)
        return out

    def root_age(t,b,X,U,lo,hi):
        nonlocal factors
        o.pay();p=polynomial(t,b)
        if not any(p):return Disc(0)
        side='lo' if evaluate(p,lo)==0 else 'hi' if evaluate(p,hi)==0 else None
        if side is None:return (t(X)-b(X)).power(mp.mpf('.5'))
        endpoint=lo if side=='lo' else hi;quotient=factor(p,endpoint);k=1
        if evaluate(quotient,endpoint)==0:quotient=factor(quotient,endpoint);k=2
        factors+=1;V=U if side=='lo' else 1-U
        den=(m(t.d0)+m(t.d1)*X)*(m(b.d0)+m(b.d1)*X)
        rest=(m(quotient[0])+m(quotient[1])*X)/den*m(hi-lo)**k*((-1)**k if side=='hi' else 1)
        for _ in range(k):rest=rest*(35+V*(-84+V*(70-20*V)))
        out=rest.power(mp.mpf('.5'))
        for _ in range(k):out=out*V*V
        return out

    def modulus(d,U,lo,hi,template):
        ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg
        X=height(U,m(lo),m(hi));bound=mp.mpf(0)
        for g,start,stop,(bg,birth) in template:
            o.pay();f=o.groups[g][0];bf=o.groups[bg][0]
            b=birth(X)
            theta=bf['th0']+(b-bf['t0'])/(bf['t1']-bf['t0'])*(bf['th1']-bf['th0'])
            S=((ts-theta)/(ts-tr)).power(alpha)*sm
            u0=root_age(start,birth,X,U,lo,hi);u1=root_age(stop,birth,X,U,lo,hi)
            if u0.c>u1.c:raise Unsupported('age order')
            dv=(sum(f['c1'])-sum(f['c0']))/(f['t1']-f['t0'])
            ur=max(u0.r,u1.r);um=max(abs(u0.c),abs(u1.c))
            gamma0=1-(sum(f['c0'])+dv*(b.c+u0.c*u0.c-f['t0']))/H
            gamma1=1-(sum(f['c0'])+dv*(b.c+u1.c*u1.c-f['t0']))/H
            uncertainty=abs(dv)/H*(b.r+2*um*ur+ur*ur)+mp.mpf('1e-38')
            if min(gamma0,gamma1)<=uncertainty:raise Unsupported('geometry branch')
            bound+=S.upper()*4*(p1,p2)[d]/diam*H/M*(u1-u0).upper()*mp.sqrt(max(gamma0,gamma1)+uncertainty)
        return bound

    def panel(d,lo,hi,a,b,depth,template):
        nonlocal serial,attempts,constant_panels
        o.pay();attempts+=1;mid=(a+b)/2;width=b-a
        mass=material_mass(a,b,m(lo)*H,m(hi)*H,H)
        upper=len(o.groups)*sm*4*o.cfg[6+d]/diam*H/M*mp.sqrt(q-o.groups[0][0]['t0'])
        value=upper*mass/2;error=value;method='positive_range'
        # All event times constant => S0 and Gamma history are height invariant.
        maps=[t for _,s,e,(_,birth) in template for t in (s,e,birth)]
        if all(t.n1*t.d0==t.n0*t.d1 for t in maps):
            value=o.point(d,m((lo+hi)/2)*H,q)[0]*mass
            error=mp.mpf('1e-35')*mass*(1+abs(value));method='exact_uniform';constant_panels+=1
        else:
            try:
                U=Disc(mid,width/4*(rho+1/rho))
                bound=modulus(d,U,lo,hi,template)*jacobian(U,m(lo)*H,m(hi)*H,H).upper()
                spatial=4*width*bound*rho**(-28)/(1-1/rho)
                sampled=mp.fsum(w*o.point(d,height(Disc(mid+width*x/2),m(lo)*H,m(hi)*H).c,q)[0]*
                    jacobian(Disc(mid+width*x/2),m(lo)*H,m(hi)*H,H).c for x,w in zip(nodes,weights))*width/2
                spatial+=mp.mpf('1e-35')*(mass+width*bound)
                if spatial<error:value=sampled;error=spatial;method='factored_analytic_gauss'
            except Unsupported:pass
        serial+=1
        return (-error,serial,dict(domain=d,lo=lo,hi=hi,left=a,right=b,depth=depth,value=value,error=error,method=method,template=template))

    failure=None
    try:
        for d in range(2):
            cuts={F(0),F(1)}
            for t0,t1,domains in raw:
                o.pay()
                if t0>=query:break
                A,B,C,D,_=domains[d]
                for f in (F(0),(min(query,t1)-t0)/(t1-t0)):
                    cuts.add(min(F(1),max(F(0),(A+f*B)/(C+f*D))))
            cuts=sorted(cuts)
            for lo,hi in zip(cuts,cuts[1:]):heapq.heappush(heap,panel(d,lo,hi,mp.mpf(0),mp.mpf(1),0,templates(d,lo,hi)))
        while True:
            value=sum(p[2]['value'] for p in heap);error=-sum(p[0] for p in heap)
            rounding=abs(value-mp.mpf(float(value)))
            if error+rounding<=mp.mpf(float(2e-15)):break
            if len(heap)>=panel_limit:raise RuntimeError('panel limit')
            _,_,p=heapq.heappop(heap)
            if p['depth']>=64:raise RuntimeError('depth limit')
            mid=(p['left']+p['right'])/2
            for a,b in ((p['left'],mid),(mid,p['right'])):
                heapq.heappush(heap,panel(p['domain'],p['lo'],p['hi'],a,b,p['depth']+1,p['template']))
    except RuntimeError as exc:failure=str(exc)
    result=dict(kind=kind,work=o.work,panels=len(heap),attempts=attempts,seconds=time.monotonic()-o.started,
        factors=factors,constant_panels=constant_panels,query=str(query))
    if failure:result.update(status='REFUSED',reason=failure,unaccepted_error_bound=str(-sum(p[0] for p in heap)))
    else:
        proof_work=o.work;value=mp.mpf(float(value));error+=rounding
        try:
            truth,estimate=o.full(q)
            assert abs(value-truth)<=error,(value,truth,error)
            result.update(status='SELECTED_FACTORED_TRANSFORMED_ENCLOSURE_PASS',proof_work=proof_work,
                verification_work=o.work-proof_work,value=str(value),allowance=str(error),
                independent_error=str(abs(value-truth)),oracle_estimated_error=str(estimate))
        except (RuntimeError,AssertionError) as exc:
            result.update(status='VERIFICATION_REFUSED',reason=str(exc),proof_work=proof_work)
        result.update(work=o.work,seconds=time.monotonic()-o.started,range_panels=sum(p[2]['method']=='positive_range' for p in heap),maximum_depth=max(p[2]['depth'] for p in heap))
    result.update(script_sha256=sha(__file__),native_record_sha256=sha(owner),input_sha256=sha(source),work_limit=work_limit,panel_limit=panel_limit,
        native_input_and_observed_path_exact=True,
        native_cost_qualified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False,
        arithmetic='Conditional high-precision discs/ideal Gauss, not formal interval or native arithmetic proof.')
    OUTPUT.mkdir(exist_ok=True);number=1
    while (OUTPUT/f'{kind}-{number:03d}.json').exists():number+=1
    (OUTPUT/f'{kind}-{number:03d}.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUTPUT/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes())
    print(json.dumps(result,indent=2))
if __name__=='__main__':run(*sys.argv[1:])
