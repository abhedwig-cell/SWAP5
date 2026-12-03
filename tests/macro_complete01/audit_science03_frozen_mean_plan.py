"""Derive a positive frozen-root mean polynomial with a uniform analytic tail."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
ROOT=PREVIOUS.parent;RAW=ROOT/'mean-contract'
B=lambda x:D.from_float(float(x))
def power(x,a):return (x.ln()*a).exp()
def run(opt):
    start=time.monotonic();r=json.loads((RAW/(opt+'-result.json')).read_text());lines=Path(r['input']).read_text().splitlines();_,nf,nq,_=map(int,lines[0].split())
    h=list(map(B,lines[1].split()));p=B(lines[2]);nodes=[list(map(B,l.split())) for l in lines[3:3+nq]]
    frames=[list(map(B,(lines[3+nq+2*i]+' '+lines[4+nq+2*i]).split())) for i in range(nf)]
    now=h[0];dt=frames[-1][1]-frames[-1][0];alpha=h[9];gamma=4*p/h[4]*(1-frames[0][4]/h[3]).sqrt();M=h[5];norm=h[6]-h[7]
    roots=[];work=0
    for f in frames[1:-2]:
        begin,end,t0,t1,C0,C1,left,right=f;width=right-left;span=end-begin
        if width==0:continue
        for xn,wn in nodes:
            work+=1;v=(xn+1)/2;y=v*v;q=1-y;deficit=h[6]-t0+(t0-t1)*q
            coefficient=gamma/M*width*wn*v*h[8]*power(deficit/norm,alpha)
            roots.append((coefficient,now-end+span*y))
    assert len(roots)==48 and all(c>0 and a>dt for c,a in roots)
    rho=max(dt/a for c,a in roots);A=gamma*h[8]/power(norm,alpha);speed=(frames[-1][-1]-frames[-1][-2])/dt
    L=speed*A*power(dt,(2*alpha+1)/2)/(2*alpha+1);goal=D('1e-26');target=power(goal/L,1/alpha)
    current=[c/(2*a.sqrt()) for c,a in roots];coeff=[sum(current)];degree=None
    for n in range(65):
        work+=len(roots);current=[z*(D(n)+D('.5'))/(n+2)*dt/a for z,(c,a) in zip(current,roots)];coeff.append(sum(current))
        if coeff[-1]/(1-rho)<=target/4:degree=n;break
    assert degree is not None
    plan_work=work;samples=[]
    for delta in [D(i)/64 for i in range(65)]+[D(2)**(-i) for i in range(0,121,10)]:
        age=dt*delta;value=D(0);pow_delta=D(1)
        for n in range(degree+1):
            work+=1;value+=coeff[n]*pow_delta;pow_delta*=delta;tail=coeff[n+1]*pow_delta/(1-rho*delta)
            if tail<=target/2:break
        exact=sum(c/(a.sqrt()+(a-age).sqrt()) for c,a in roots)
        rounding=4096*D(2)**-112*(abs(value)+abs(tail));bound=tail+rounding
        assert exact-value>=-D('1e-90') and exact-value<=tail+D('1e-90')
        source_bound=L*power(bound,alpha) if bound else D(0)
        assert source_bound<=goal
        samples.append(dict(delta=str(delta),degree=n,positive_polynomial=str(value),exact=str(exact),tail=str(tail),rounding=str(rounding),mean_error=str(exact-value),uniform_source_error_bound=str(source_bound)))
    assert work<20000 and time.monotonic()-start<20
    result=dict(status='POSITIVE_FROZEN_ROOT_TAYLOR_MEAN_UNIFORM_TAIL_AND_HOLDER_SOURCE_CONTRACT_DERIVED',input_sha256=r['input_sha256'],frozen_roots=len(roots),rho_max=str(rho),degree=degree,coefficients=list(map(str,coeff)),mean_error_target=str(target),source_error_target=str(goal),holder_prefactor=str(L),plan_work=plan_work,total_work=work,samples=samples,
      derivation='For each completed positive root c*sqrt(a-age), its mean difference is c/(sqrt(a)+sqrt(a-age))=(c/sqrt(a))*sum_{k>=0}b_(k+1)*(age/a)^k, b1=1/2, b_(k+2)/b_(k+1)=(k+1/2)/(k+2). All coefficients positive. With tau=age/dt and Ck=b_(k+1)*sum(c/sqrt(a)*(dt/a)^k), every omitted term ratio<=rho_max*tau<1. Hence0<=true_mean-Pn(tau)<=C_(n+1)*tau^(n+1)/(1-rho_max*tau), uniformly0<=age<=dt. Keep the last accepted growing frame and current partial frame exact; only older frozen positive roots enter this plan.',
      source_error='For0<alpha<1 and nonnegative means, |m^alpha-p^alpha|<=|m-p|^alpha. Thus entire young-rate error is <= L*delta_mean^alpha, L=speed*A*dt^((2alpha+1)/2)/(2alpha+1), independent of a sampled derivative lower bound. Reserve1e-26 of the original1e-24 coarse/fine budget; no threshold enlargement. Exact stable evaluation remains mandatory for cut signs, the last accepted frame, current partial frame and zero-age limit. Positive plan never changes accepted source history or any physical wall integral.',
      native_plan='Charge each actually prepared root coefficient and every actually evaluated polynomial term. During a young source query stop at the first positive polynomial degree whose analytic tail plus explicit real128 rounding allowance satisfies the fixed source bound. If not enough work or positivity/certification fails, refuse or use full paid exact evaluation without resetting the budget. Add the uniform compression bound to the quadrature error stop, not to its tolerance.',
      scope='Analytic real-arithmetic tail/Hölder enclosure plus finite Decimal100 exact-input tests on78ages. Real128 scalar/libm/rounding behavior still needs native qualification; this is not yet a completed independent source integral or IEEE certificate. Not a new contact law, quadrature order, model solver or native accepted cache.',seconds=time.monotonic()-start,full_macro_goal_achieved=False)
    (RAW/(opt+'-plan-contract.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status'],'degree',degree,'plan',plan_work,'total',work,'rho',str(rho)[:22]);return result
if __name__=='__main__':
    with localcontext() as c:
        c.prec=100;a=run('O0');b=run('O2');assert a['samples']==b['samples'] and a['coefficients']==b['coefficients']
