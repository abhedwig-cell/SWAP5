"""Independent Decimal100 exact input identity and physical-lag divided difference."""
import json,time,hashlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
ROOT=PREVIOUS.parent;RAW=ROOT/'mean-contract'
B=lambda x:D.from_float(float(x))
def power(x,a):return (x.ln()*a).exp()
def audit(opt):
    start=time.monotonic();r=json.loads((RAW/(opt+'-result.json')).read_text());assert r['native']['returncode']==0 and r['native']['seconds']<20
    source=Path(r['input']);assert sha(source)==r['input_sha256'];lines=source.read_text().splitlines();nd,nf,nq,nt=map(int,lines[0].split());assert (nd,nf,nq,nt)==(1,9,8,0)
    h=list(map(B,lines[1].split()));p=B(lines[2]);nodes=[list(map(B,l.split())) for l in lines[3:3+nq]]
    frames=[]
    for i in range(nf):frames.append(list(map(B,(lines[3+nq+2*i]+' '+lines[4+nq+2*i]).split())))
    now=h[0];dt=frames[-1][1]-frames[-1][0];alpha=h[9];gamma=4*p/h[4]*(1-frames[0][4]/h[3]).sqrt();M=h[5];norm=h[6]-h[7]
    cold=gamma*h[8]*power((h[6]-frames[0][2])/norm,alpha)*frames[0][6]/M
    roots=[]
    for f in frames[:-1]:
        begin,end,t0,t1,C0,C1,left,right=f;width=right-left;span=end-begin
        if width==0:continue
        assert C0==C1==frames[0][4]
        for xn,wn in nodes:
            v=(xn+1)/2;y=v*v;q=1-y;deficit=h[6]-t0+(t0-t1)*q
            coefficient=gamma/M*width*wn*v*h[8]*power(deficit/norm,alpha)
            roots.append((coefficient,now-end+span*y))
    begin,end,t0,t1,C0,C1,left,right=frames[-1];assert end==now and t1==h[6]
    pending=[]
    for xn,wn in nodes:
        v=(xn+1)/2;y=v*v;q=1-y
        coeff=gamma/M*(right-left)*wn*y*h[8]*power((h[6]-t0)/norm,alpha)*dt.sqrt()*power(y,alpha)
        pending.append((coeff,q/y))
    ref=cold*(now-h[1]).sqrt()+sum(c*a.sqrt() for c,a in roots)+sum(c for c,z in pending)
    limit=cold/(2*(now-h[1]).sqrt())+sum(c/(2*a.sqrt()) for c,a in roots)+sum(c*(D('1.5')-alpha*z)/dt for c,z in pending)
    def at_lag(age):
        delta=age/dt;rr=1-delta
        previous=cold*(now-h[1]-age).sqrt()+sum(c*(a-age).sqrt() for c,a in roots)
        if rr>0:previous+=sum(c*power(rr,D('1.5'))*power(1+delta*z,alpha) for c,z in pending)
        return (ref-previous)/age
    parsed=[l.split() for l in r['native']['stdout'].splitlines()]
    qpref=D(next(t[3] for t in parsed if t[0]=='MEAN_OWNER'));qplimit=D(next(t[1] for t in parsed if t[0]=='MEAN_LIMIT'))
    assert abs(ref-qpref)<D('1e-35') and abs(limit-qplimit)<D('1e-35')
    rows=[]
    for t in parsed:
        if t[0]!='MEAN_LAG':continue
        exponent=int(t[1]);delta=D(2)**(-exponent);age=dt*delta;exact=at_lag(age);stable=D(t[6]);naive=D(t[5]);rounded=D(t[4])
        assert exact>0 and abs(exact-stable)<D('1e-35'),(exponent,exact,stable)
        rows.append(dict(exponent=exponent,age=str(age),exact_mean=str(exact),stable_mean=str(stable),stable_absolute_error=str(abs(exact-stable)),naive_relative_error=str(abs(naive-exact)/exact),absolute_day_age_lost=rounded==0,naive_mean_zero=naive==0))
    assert len(rows)==13 and all(x['naive_mean_zero'] for x in rows if x['exponent']>=90)
    assert all(x['absolute_day_age_lost'] for x in rows if x['exponent']>=100)
    assert int(next(t[1] for t in parsed if t[0]=='MEAN_WORK'))==1812
    result=dict(status='PHYSICAL_LAG_MEAN_IDENTITY_DECIMAL100_AND_REAL128_PASS_ABSOLUTE_DAY_LOSS_DEMONSTRATED',input_sha256=r['input_sha256'],reference=str(ref),derivative_limit=str(limit),samples=rows,
      formula='Completed positive root c*sqrt(a): mean difference c/(sqrt(a)+sqrt(a-age)). Pending theta_s frame with delta=age/dt, y=v^2>0,q=1-y has contribution c*[1-(1-delta)^1.5*(1+delta*q/y)^alpha]/age. Evaluate its bracket as -expm1(1.5*log1p(-delta)+alpha*log1p(delta*q/y)); endpoint delta1 is1, delta0 gives(1.5-alpha*q/y)/dt. The pending coefficient here includes y^alpha. Signed individual pending differences remain signed; only the full physical mean is positive.',
      series='For |z|<=1/8 use analytic log1p/expm1 Taylor terms bounded at64 and stop at real128 relative epsilon. Log remainder after64terms <=|z|^65/(65*(1-|z|)); exp remainder <=exp(|z|)*|z|^65/65!. General calls use intrinsic log/exp away from cancellation. No model or source integral evaluated in this diagnostic.',
      scope='Exact current nine raw frames: initial plus seven accepted grown supports and pending event frame.13 literal ages, finite Decimal100 cross-check within1e-35 and analytic zero-age derivative limit, not a formal IEEE/all-age/source-integral certificate. This proves an independent oracle numerical defect at tiny physical ages; it does not yet prove that defect caused its20kquadrature refusal.',work=1812,seconds=time.monotonic()-start,full_macro_goal_achieved=False)
    assert result['seconds']<20
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status'],result['seconds']);return result
if __name__=='__main__':
    with localcontext() as c:
        c.prec=100;a=audit('O0');b=audit('O2');assert a['samples']==b['samples'] and a['reference']==b['reference'] and a['derivative_limit']==b['derivative_limit']
