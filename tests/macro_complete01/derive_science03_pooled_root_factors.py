"""Exact rational contact-age endpoint factors and analytic continuation controls.

No floating near-zero test grants a factor. Every reported factor divides the
actual binary64-input rational numerator exactly. Native structural provenance
and complete transformed-integral qualification remain pending.
"""
import json,time
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from audit_science03_pooled_stock_native import parse
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from derive_science03_pooled_outer_enclosure import Disc,Unsupported
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-transform-contract';RAW.mkdir(exist_ok=True)
def m(x):return mp.mpf(x.numerator)/x.denominator if isinstance(x,F) else mp.mpf(x)
@dataclass
class TimeMap:
    n0:F;n1:F;d0:F;d1:F
    def at(self,x):return (self.n0+self.n1*x)/(self.d0+self.d1*x)
    def __call__(self,X):return (m(self.n0)+m(self.n1)*X)/(m(self.d0)+m(self.d1)*X)
def constant(t):return TimeMap(t,F(0),F(1),F(0))
def polynomial(s,b):
    return [s.n0*b.d0-b.n0*s.d0,s.n0*b.d1+s.n1*b.d0-b.n0*s.d1-b.n1*s.d0,s.n1*b.d1-b.n1*s.d1]
def evaluate(p,x):return p[0]+x*(p[1]+x*p[2])
def small(U):return U*U*U*U*(35+U*(-84+U*(70-20*U)))
def factor(p,root):
    q=[p[1]+p[2]*root,p[2],F(0)]
    assert [-root*q[0],q[0]-root*q[1],q[1]]==p
    return q
def run():
    mp.mp.dps=70;started=time.monotonic();work=0
    def pay():
        nonlocal work
        work+=1;assert work<=20000 and time.monotonic()-started<20
    record=ROOT/'pooled-reference-publication/O0-result.json';r=json.loads(record.read_text());input=Path(r['input']);data=parse(input.read_bytes())
    assert data['domains']==data['nodes']==2
    groups=[data['frames'][i:i+2] for i in range(0,len(data['frames']),2)];raw=[]
    for group in groups:
        t0,t1=map(F.from_float,group[0]['time'][:2]);domains=[]
        for d in range(2):
            A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
            end=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
            C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C
            B=end-A;span=t1-t0
            domains.append((A,B,C,D,TimeMap(t0*B-span*A,-t0*D+span*C,B,-D)))
        raw.append((t0,t1,domains))
    birth_query=raw[-1][2][1][-1].at(F.from_float(.1))
    cases=[]
    for kind,query in (('end',F(4)),('birth',birth_query)):
        for d in range(2):
            cuts={F(0),F(1)}
            for t0,t1,domains in raw:
                if t0>=query:break
                A,B,C,D,rootmap=domains[d]
                for f in (F(0),(min(query,t1)-t0)/(t1-t0)):
                    cuts.add(min(F(1),max(F(0),(A+f*B)/(C+f*D))))
            cuts=sorted(cuts)
            for lo,hi in zip(cuts,cuts[1:]):
                mid=(lo+hi)/2;last=None;birth=None
                for g,(t0,t1,domains) in enumerate(raw):
                    if t0>=query:break
                    A,B,C,D,rootmap=domains[d];f=(min(query,t1)-t0)/(t1-t0)
                    g0=A-mid*C;g1=g0+f*(B-mid*D)
                    if max(g0,g1)<=0:continue
                    start=constant(t0) if g0>0 else rootmap
                    stop=constant(min(query,t1)) if g1>0 else rootmap
                    if stop.at(mid)<=start.at(mid):continue
                    if last is None or start.at(mid)!=last:birth=start
                    last=stop.at(mid)
                    for endpoint,t in (('age0',start),('age1',stop)):
                        pay();p=polynomial(t,birth)
                        if all(v==0 for v in p):continue
                        side='lo' if evaluate(p,lo)==0 else 'hi' if evaluate(p,hi)==0 else None
                        if side is None:continue
                        root=lo if side=='lo' else hi;q=factor(p,root);multiplicity=1
                        if evaluate(q,root)==0:q=factor(q,root);multiplicity=2
                        width=m(hi-lo);uc=mp.mpf('.03') if side=='lo' else mp.mpf('.97');radius=mp.mpf('.04')
                        U=Disc(uc,radius);V=U if side=='lo' else 1-U
                        X=m(lo)+width*small(U) if U.c<=mp.mpf('.5') else m(hi)-width*small(1-U)
                        pay();unfactored_supported=True
                        try:(t(X)-birth(X)).power(mp.mpf('.5'))
                        except Unsupported:unfactored_supported=False
                        quotient=m(q[0])+X*m(q[1]);denominator=(m(t.d0)+X*m(t.d1))*(m(birth.d0)+X*m(birth.d1))
                        rest=quotient/denominator*((-1)**multiplicity if side=='hi' else 1)*width**multiplicity
                        for _ in range(multiplicity):rest=rest*(35+V*(-84+V*(70-20*V)))
                        supported=True
                        try:
                            square=V*V;root_disc=rest.power(mp.mpf('.5'))
                            for _ in range(multiplicity):root_disc=root_disc*square
                        except Unsupported:supported=False
                        maximum=mp.mpf(0);identity_error=mp.mpf(0)
                        if supported:
                            for j in range(8):
                                pay();u=uc+radius*mp.exp(1j*mp.pi*j/4);v=u if side=='lo' else 1-u
                                x=m(lo)+width*u**4*(35+u*(-84+u*(70-20*u)))
                                den=(m(t.d0)+m(t.d1)*x)*(m(birth.d0)+m(birth.d1)*x)
                                rr=(m(q[0])+m(q[1])*x)/den*((-1)**multiplicity if side=='hi' else 1)*width**multiplicity
                                rr*= (35+v*(-84+v*(70-20*v)))**multiplicity
                                factored=v**(2*multiplicity)*mp.sqrt(rr)
                                original_age=(m(p[0])+x*(m(p[1])+x*m(p[2])))/den
                                error=abs(factored**2-original_age);identity_error=max(identity_error,error)
                                assert error<mp.mpf('1e-55')*max(1,abs(original_age))
                                maximum=max(maximum,abs(factored-root_disc.c));assert abs(factored-root_disc.c)<=root_disc.r
                            u=uc;v=u if side=='lo' else 1-u;x=m(lo)+width*u**4*(35+u*(-84+u*(70-20*u)))
                            rr=(m(q[0])+m(q[1])*x)/((m(t.d0)+m(t.d1)*x)*(m(birth.d0)+m(birth.d1)*x))
                            rr*=((-1)**multiplicity if side=='hi' else 1)*width**multiplicity*(35+v*(-84+v*(70-20*v)))**multiplicity
                            original_age=((m(t.n0)+m(t.n1)*x)/(m(t.d0)+m(t.d1)*x)-
                                (m(birth.n0)+m(birth.n1)*x)/(m(birth.d0)+m(birth.d1)*x))
                            assert abs(v**(2*multiplicity)*mp.sqrt(rr)-mp.sqrt(original_age))<mp.mpf('1e-55')
                        cases.append(dict(query=kind,domain=d+1,strip=[str(lo),str(hi)],group=g+1,age=endpoint,side=side,
                            multiplicity=multiplicity,numerator=list(map(str,p)),quotient=list(map(str,q)),exact_rational_factor=True,
                            unfactored_disc_supported=unfactored_supported,factored_disc_supported=supported,maximum_identity_error=str(identity_error),maximum_disc_difference=str(maximum)))
    assert cases and all(c['factored_disc_supported'] for c in cases) and any(not c['unfactored_disc_supported'] for c in cases)
    result=dict(status='SELECTED_EXACT_RATIONAL_ENDPOINT_ROOT_FACTORS_AND_ANALYTIC_DISC_CONTROLS_PASS',cases=cases,work=work,seconds=time.monotonic()-started,
        input_sha256=sha(input),script_sha256=sha(__file__),birth_query=str(birth_query),
        scope='Exact factors at the selected native binary64 inputs. Complex samples control the derived identity/enclosure; no complete spatial/native eligibility claim.',
        native_factor_implementation=False,complete_spatial_enclosure_qualified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'root-factors.json').write_text(json.dumps(result,indent=2)+'\n')
    (RAW/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes())
    print(result['status'],len(cases),'factors',work,'work')
if __name__=='__main__':run()
