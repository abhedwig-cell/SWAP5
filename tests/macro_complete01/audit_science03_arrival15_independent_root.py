"""Independent conservative full-source interval at both native adjacent days.

Every old support is retained or proved Darcy over its entire age interval.
No native cut, cache coefficient, birth slope table or source rate is used to
construct the interval. Native rates are compared only AFTER construction.
"""
import json,time
from pathlib import Path
from decimal import Decimal as D,localcontext
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-policy-diagnostic';B=lambda s:D.from_float(float(s))
def load(p):return json.loads(Path(p).read_text())
def one(opt):
    started=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    dump=load(ROOT/'arrival15-diagnostic'/(opt+'-frames.json'))['trial']['stdout']
    ls=[l.split() for l in dump.splitlines()]
    begin,epoch,Mref,C,W=map(B,next(l[1:] for l in ls if l[0]=='ARRIVAL15_OWNER'))
    frames=[list(map(B,l[2:])) for l in ls if l[0]=='ARRIVAL15_FRAME']
    inp=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(inp[0].split()[1])
    ns=int(inp[1]);q=[tuple(map(B,l.split())) for l in inp[2:2+ns]]
    nf=int(inp[2+ns]);flux=[tuple(map(B,l.split())) for l in inp[3+ns:3+ns+nf]]
    orig=load(ROOT/'arrival15-diagnostic'/(opt+'-result.json'))
    fixed=next(l.split() for l in orig['trial']['stdout'].splitlines() if l.lstrip().startswith('ARRIVAL15_SOURCE'))
    A,alpha,Dcoef=map(B,fixed[5:8]);seed=A/Mref;eps=D(2)**-52
    initial=seed*(ts-frames[0][2])**alpha*frames[0][-2]
    atoms=[(epoch,initial)];positive=[];globalM=D(0)
    for f in frames:
        pay();t0,t1,th0,th1,w0,w1=f
        if w0==w1:continue
        assert t1>t0 and w1>w0 and ts>max(th0,th1)
        width=w1-w0;span=t1-t0;d0=ts-th0;delta=th0-th1;qa=qb=post=D(0)
        for x,w in q:
            pay();u=(x+1)/2;v=u*u;z=d0+delta*(1-v)
            atoms.append((t1-span*v,seed*width*w*u*z**alpha))
            qa+=w*v*D('1.5')*d0**alpha
            qb+=w*v*(D('1.5')*z**alpha+alpha*delta*(1-v)*z**(alpha-1))
            post+=w/2*max(d0,d0+delta)**alpha
        assert qa>0 and qb>0
        globalM+=seed*width/span.sqrt()*max(qa,qb,post)
        positive.append(f)
    earliest=min(f[0] for f in positive);assert earliest>epoch and frames[0][-1]==frames[0][-2]
    globalM+=initial/(2*(earliest-epoch).sqrt());globalM*=1+4096*eps
    Wq=sum(w for x,w in flux);WX=sum(w*x for x,w in flux);Qfac=max(D(1),(Wq+abs(WX))/2)*(1+2048*eps)
    trial=load(RAW/(opt+'-result.json'))['trial'];lines=[l.split() for l in trial['stderr'].splitlines()]
    roots=[list(map(B,l[1:])) for l in lines if l[0]=='ARRIVAL15_ROOT']
    signs=[list(map(B,l[1:])) for l in lines if l[0] in ('ARRIVAL15_SIGN','ARRIVAL15_SIGN_FALLBACK')]
    targets={d for r in roots for d in r[:2]};proofs={}
    for now in sorted(targets):
        matching=[s for s in signs if s[0]==now];assert matching
        wet=matching[0][1];dt=now-begin;speed=(wet-frames[-1][-1])/dt
        assert speed>0
        T=D(0)
        for birth,c in atoms:
            pay();T+=c*(now-birth).sqrt()
        d0=ts-frames[-1][3];Bnew=seed*speed*d0**alpha;p0=p1=ss=D(0)
        for x,w in q:
            pay();u=(x+1)/2;v=u*u;ss+=w*v;p0+=w*v*v**alpha
            p1+=w*v*(D('1.5')*v**alpha-alpha*(1-v)*v**(alpha-1))
        assert p1>0
        T+=Bnew*dt**D('1.5')*p0
        M=max(globalM,globalM+D('1.5')*Bnew*dt.sqrt()*ss)*(1+4096*eps)
        lower_clock=initial/(2*(now-epoch).sqrt())
        timepad=8*eps*max(D(1),abs(now));E=D('8e-15')+2*M*timepad+256*eps*(abs(T)+D('8e-15'))
        # Analytic inherited max primitive, with full reference uncertainty.
        def inherited(Tvalue):
            phi=A*Tvalue**alpha/(2*(now-epoch).sqrt())
            e1=phi-Dcoef*(wet-frames[0][-2]);e0=e1-Dcoef*frames[0][-2]
            return frames[0][-2]*(e0+e1)/2 if e0>=0 else max(D(0),e1)**2/(2*Dcoef)
        initial_lo=inherited(max(D(0),T-E));initial_hi=inherited(T+E)
        past_upper=D(0);supports=[]
        for f in positive:
            pay();t0,t1,th0,th1,w0,w1=f;span=t1-t0;extent=w1-w0;v=extent/span;tau=now-t1
            xmin=tau-timepad;xmax=tau+span+timepad;assert xmin>0
            base=wet-w1;baselo=base-2*v*timepad-256*eps*(abs(wet)+abs(w1))
            q0=baselo-v*tau
            assert baselo+v*(xmin-tau)>0
            aa=M*v*(2*alpha-3);bb=M*q0*(2*alpha-1)-3*E*v;cc=-E*q0
            points=[xmin,xmax];disc=bb*bb-4*aa*cc
            if disc>=0:
                for root in ((-bb-disc.sqrt())/(2*aa),(-bb+disc.sqrt())/(2*aa)):
                    if xmin<root<xmax:points.append(root)
            ratios=[]
            for x in points:
                pay();ratios.append(A*(M*x+E)**alpha/(2*x.sqrt()*Dcoef*(baselo+v*(x-tau))))
            R=max(ratios)*(1+4096*eps)
            Dmax=Dcoef*(base+extent+2*v*timepad+256*eps*(abs(wet)+abs(w1)))
            upper=(extent+2*v*timepad)*max(D(0),R-1)*Dmax*Qfac*(1+4096*eps)
            past_upper+=upper;supports.append(dict(begin=str(t0),end=str(t1),ratio_upper=str(R),positive_excess_upper=str(upper),stationary_points=len(points)-2))
        L=lower_clock*(1-4096*eps);upper_clock=M+E/dt
        Hmin=A*L**alpha-2*Dcoef*speed*dt**((3-2*alpha)/2);assert Hmin>0
        F=D(0)
        for x,w in flux:
            pay();u=(x+1)/2;den=u*u+(1-u)**2;jac=2*u*(1-u)/den**2
            F+=w/2*(u*u/den)**(2*alpha)*jac
        measure=D(1)/(2*alpha+1)
        young_lo=speed*dt**(alpha+D('.5'))*Hmin*min(F,measure)*(1-4096*eps)
        young_hi=speed*dt**(alpha+D('.5'))*A*upper_clock**alpha*max(F,measure)*(1+4096*eps)
        darcy=Dcoef*wet*wet/2
        lo=darcy+initial_lo+young_lo;hi=darcy+initial_hi+past_upper+young_hi
        roundoff=4096*eps*max(abs(lo),abs(hi));lo-=roundoff;hi+=roundoff
        assert lo<hi
        results=[]
        for s in matching:
            day,ww,dmass,h,lower_rate,native_rate,native_error,native_res,native_sign_error=s
            assert lo<=native_rate<=hi
            residual_lo=dmass-dt*(lower_rate+hi);residual_hi=dmass-dt*(lower_rate+lo)
            residual_pad=512*eps*(abs(dmass)+dt*(abs(lower_rate)+abs(hi)))
            residual_lo-=residual_pad;residual_hi+=residual_pad
            if now==min(targets):assert residual_lo>0
            else:assert residual_hi<0
            results.append(dict(native_residual=str(native_res),native_error=str(native_sign_error),independent_residual_interval=list(map(str,(residual_lo,residual_hi)))))
        proofs[str(now)]=dict(source_interval=list(map(str,(lo,hi))),native_comparisons=results,global_clock_upper=str(M),
            past_excess_upper=str(past_upper),inherited_interval=list(map(str,(initial_lo,initial_hi))),young_interval=list(map(str,(young_lo,young_hi))),supports=supports)
    elapsed=time.monotonic()-started;assert elapsed<20
    return dict(proofs=proofs,work=work,seconds=elapsed,clock_upper=str(globalM))

def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    r=dict(status='INDEPENDENT_COMPLETE_SOURCE_INTERVALS_CERTIFY_ADJACENT_NATIVE_ROOT_SIGNS',profiles=profiles,
        scope='Actual own14rawhistory and both native adjacent days at step15. Conditional frozen8/positive24rule and stated arithmetic/library pads; includes every inherited/past/current positive contribution. No production/source query or cache/cut/slope-table reuse and no IEEE/globalODE claim.',
        method='Global positive-cohort partial/frozen derivative envelopes plus inherited seed. Whole-support Phi/Darcy ratio maxima evaluated at endpoints and every stationary quadratic root, then nonzero positive excess bounded by widened spatial measure times maximum excess, with positive moving-cut quadrature factor. Analytic inherited primitive and full-support young interval retained; independent complete-source intervals keep strict opposite native adjacent signs even though coarser than the native rate-error intervals.',
        native_error_limit='This independently certifies source membership in a conservative complete interval and the actual bracket signs. It does not assert that every point of this coarser interval must fit the tighter reported native source uncertainty.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'independent-root.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);print('work',a['work'])

if __name__=='__main__':run()
