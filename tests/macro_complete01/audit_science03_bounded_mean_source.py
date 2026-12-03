"""Independent physical event audit and exact declared source compression budget."""
import json,math,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha,command
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'seven-event'
B=lambda x:D.from_float(float(x))
def power(x,a):return (x.ln()*a).exp()
def load(p):return json.loads(Path(p).read_text())
def plan_audit(result):
    inp=Path(result['input']);rows=inp.read_text().splitlines();_,nf,nq,_=map(int,rows[0].split());h=list(map(B,rows[1].split()));p=B(rows[2]);nodes=[list(map(B,l.split())) for l in rows[3:3+nq]]
    frames=[list(map(B,(rows[3+nq+2*i]+' '+rows[4+nq+2*i]).split())) for i in range(nf)]
    now=h[0];dt=frames[-1][1]-frames[-1][0];alpha=h[9];gamma=4*p/h[4]*(1-frames[0][4]/h[3]).sqrt();M=h[5];norm=h[6]-h[7]
    roots=[]
    for begin,end,t0,t1,C0,C1,left,right in frames[:-2]:
        if right==left:continue
        for xn,wn in nodes:
            v=(xn+1)/2;y=v*v;q=1-y;deficit=h[6]-t0+(t0-t1)*q
            coefficient=gamma/M*(right-left)*wn*v*h[8]*power(deficit/norm,alpha)
            roots.append((coefficient,now-end+(end-begin)*y))
    parsed=[l.split() for l in result['native']['stdout'].splitlines()];ready=next(t for t in parsed if t[0]=='PLAN_READY');count,degree,work=map(int,ready[1:4])
    assert count==len(roots) and work==count*(degree+2)+3
    rho=max(dt/a for c,a in roots);assert abs(rho-D(ready[4]))<D('1e-32')
    cc=[c/(2*a.sqrt()) for c,a in roots];coeff=[sum(cc)]
    for k in range(degree+1):
        cc=[z*(D(k)+D('.5'))/(k+2)*dt/a for z,(c,a) in zip(cc,roots)];coeff.append(sum(cc))
    native_coeff=[D(t[2]) for t in parsed if t[0]=='PLAN_COEFFICIENT'];assert len(coeff)==len(native_coeff)==degree+2
    for a,b in zip(coeff,native_coeff):assert a>0 and abs(a-b)<D('1e-30')*a
    A=gamma*h[8]/power(norm,alpha);speed=(frames[-1][-1]-frames[-1][-2])/dt;L=speed*A*power(dt,(2*alpha+1)/2)/(2*alpha+1)
    goal=D('1e-26');target=power(goal/L,1/alpha)
    assert abs(L-D(ready[6]))<D('1e-30')*L and abs(target-D(ready[5]))<D('1e-30')*target
    assert coeff[-1]/(1-rho)<=target/4
    usage=next(t for t in parsed if t[0]=='PLAN_USAGE');assert int(usage[1])==work
    assert D(usage[4])<=target/2 and D(usage[5])<=D(usage[6]) and abs(D(usage[6])-goal)<D('1e-55')
    stops=[D(t[-1]) for t in parsed if t[0]=='YOUNG_ADAPTIVE_RESOLUTION'];assert stops[-1]+goal<=D('1e-24')
    return dict(roots=count,degree=degree,charged_preparation=work,queries=int(usage[2]),charged_terms=int(usage[3]),rho=str(rho),maximum_mean_error_bound=usage[4],maximum_whole_young_rate_bound=usage[5],reserved_rate_error=str(goal),last_coarse_fine_error=str(stops[-1]))
def run(opt):
    b=load(RAW/(opt+'-bounded-oracle.json'));assert sha(b['executable'])==b['executable_sha256']
    profiles={};negatives=[]
    for r in b['results']:
        n=r['native'];assert n['returncode']==0 and n['seconds']<20
        t=n['stdout'].splitlines()[-1].split();work,it,boxes=map(int,t[:3]);assert work<=20000 and it<=64 and boxes<=256
        pa=plan_audit(r);profiles[r['case']]=dict(work=work,iterations=it,boxes=boxes,plan=pa)
        failed=command([b['executable'],r['input'],'',work-1],RAW)
        assert failed['returncode']!=0 and failed['seconds']<20 and 'independent source-work cap' in failed['stderr']
        assert not any(len(l.split())==17 and l.split()[0].isdigit() for l in failed['stdout'].splitlines())
        negatives.append(dict(case=r['case'],declared_limit=work-1,native=failed))
        if r['case']=='five':
            old=load(RAW/(opt+'-stable-oracle.json'))['results'][1]['native'];q=list(map(D,t[3:]));previous=list(map(D,old['stdout'].splitlines()[-1].split()[3:]))
            assert abs(q[4]-previous[4])<=D('1e-26') and abs(q[3]-previous[3])<=D('1e-26')
            profiles['five']['whole_rate_difference_vs_full_stable']=str(q[4]-previous[4])
    n=load(RAW/(opt+'-native.json'));r=b['results'][0];q=list(map(D,r['native']['stdout'].splitlines()[-1].split()[3:]));lines=[l.split() for l in n['native']['stdout'].splitlines()]
    values=list(map(B,next(t[1:] for t in lines if t[0]=='FIVE_EVENT_STATE')));t0,t1=values[:2];dt=t1-t0;h=values[4:6];theta0=values[6:8];theta=values[8:10];w0=values[10:12];w=values[12:14];native=values[14:16]
    upper=q[4];F=B(.95);C=B(.05);E=8*B(1.5)/B(10)**2;wet=w[0]/C;lower=E*(D('.5')+wet-h[1]);face=F*(h[0]-h[1]+1);mass=[F*(theta[i]-theta0[i]) for i in range(2)]
    cells=[mass[0]+dt*(face-upper),mass[1]+dt*(-face-lower)];pool=sum(w[i]-w0[i] for i in range(2))-dt*(1-upper-lower);inventory=sum(mass)+sum(w[i]-w0[i] for i in range(2))-dt
    gates=list(map(B,next(t[1:] for t in lines if t[0]=='FIVE_EVENT_GATES')));reference=B(next(t[1] for t in lines if t[0]=='SEVEN_EVENT_REFERENCE'))
    diff=abs(upper-native[0]);amount=dt*diff;refdiff=abs(q[0]-reference)
    assert refdiff<D('2e-19') and max(map(abs,[*cells,pool]))<D('2e-15') and abs(inventory)<D('2e-14') and amount<gates[-1]<D('2e-15')
    bits=lambda x:struct.unpack('<Q',struct.pack('<d',x))[0];distance=abs(bits(float(upper))-bits(float(native[0])))
    old_target=D('2e-18');assert diff>old_target and distance==1
    audit=dict(status='INDEPENDENT_SEVEN_GROWN_SOURCE_CELL_POOL_NATIVE_UNCERTAINTY_AND_BUDGET_PASS_INHERITED_SUBULP_TARGET_RETAINED_FAIL',profiles=profiles,
       independent_upper_source=str(upper),native_upper_source=str(native[0]),absolute_rate_difference=str(diff),source_amount_error_cm=str(amount),native_source_amount_uncertainty_cm=str(gates[-1]),independent_reference_error=str(refdiff),cell_residual_cm=list(map(str,cells)),pool_residual_cm=str(pool),inventory_cm=str(inventory),nearest_binary64_distance=distance,rate_difference_in_ulp=str(diff/B(math.ulp(float(native[0])))),old_fixture_target=str(old_target),old_fixture_target_passed=False,native_physical_contract_passed=True,
       scope='Same actual seven-grown private half-owner and pending event, independent positive8/16physical-source integration with unchanged1e-24coarse/fine criterion including an explicit1e-26compression reserve. Only older frozen positive chronological roots compressed by derived Taylor remainder; cut signs and last accepted/current partial source remain full stable queries. Every actual prepared/evaluated coefficient charged; true work-limit one below measured refuses without final source result. Finite real128 plus Decimal100 coefficient/rho/Hölder/positive-tail verification, not a formal IEEE/all-quadrature/global-ODE certificate. The inherited2e-18absolute source target remains FAIL; actual source-amount discrepancy lies within native uncertainty.',full_macro_goal_achieved=False)
    (RAW/(opt+'-bounded-negative-controls.json')).write_text(json.dumps(negatives,indent=2)+'\n')
    (RAW/(opt+'-bounded-audit.json')).write_text(json.dumps(audit,indent=2)+'\n');print(opt,audit['status']);print(json.dumps({k:audit[k] for k in ('absolute_rate_difference','source_amount_error_cm','native_source_amount_uncertainty_cm','cell_residual_cm','rate_difference_in_ulp')}));return audit
if __name__=='__main__':
    with localcontext() as c:
        c.prec=100;a=run('O0');b=run('O2');assert a==b
