"""Independent frozen-rule cut/source enclosure at nine literal refused21 points."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement21-diagnostic';B=lambda s:D.from_float(float(s))
def load(p):return json.loads(Path(p).read_text())
def one(opt):
    started=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    diag=load(RAW/(opt+'-result.json'));decoded=load(RAW/(opt+'-frames.json'))
    units=load(ROOT/'refinement21-points'/(opt+'-result.json'))
    text=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(text[0].split()[1])
    nq=int(text[1]);q=[tuple(map(B,l.split())) for l in text[2:2+nq]]
    nf=int(text[2+nq]);flux=[tuple(map(B,l.split())) for l in text[3+nq:3+nq+nf]]
    assert len(flux)==24 and all(w>0 and -1<x<1 for x,w in flux)
    eps=D(2)**-52;cases=[]
    for capture in sorted(Path(diag['folder']).glob('point-*.parameters.txt'),key=lambda p:int(p.name.split('-')[1].split('.')[0])):
        h,hp,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef,base,T,Lold,Lnew,Lmax,Ecache,speed,H,diam,C,Mref,K,shape,parallel,smax=map(B,capture.read_text().split())
        key=capture.name.removesuffix('.parameters.txt');native=decoded['runs'][key+'.macro']
        frames=[list(map(B,l.split()[2:])) for l in native['trial']['stdout'].splitlines() if l.lstrip().startswith('ARRIVAL15_FRAME')]
        assert len(frames)==42 and frames[0][2]==frames[0][3] and frames[0][-2]==frames[0][-1]
        positive=[f for f in frames if f[-1]>f[-2]];assert len(positive)==41
        initial=A/Mref*(ts-frames[0][2])**alpha*frames[0][-2]
        accum=D(0);tcheck=initial*(now-frames[0][0]).sqrt()
        for t0,t1,th0,th1,w0,w1 in positive:
            pay();span=t1-t0;width=w1-w0;def0=ts-th0;def1=ts-th1;delta=def1-def0
            qa=qb=post=D(0);assert min(def0,def1)>0
            for x,w in q:
                pay();u=(x+1)/2;v=u*u;z=def0+delta*(1-v)
                qa+=w*v*D('1.5')*def0**alpha
                qb+=w*v*(D('1.5')*z**alpha+alpha*delta*(1-v)*z**(alpha-1))
                post+=w/2*max(def0,def1)**alpha
                tcheck+=A/Mref*width*w*u*z**alpha*(now-t1+span*v).sqrt()
            assert min(qa,qb)>0
            accum+=A/Mref*width/span.sqrt()*max(qa,qb,post)
        M=(accum+initial/(2*(min(f[0] for f in positive)-frames[0][0]).sqrt()))*(1+4096*eps)
        assert abs(T-tcheck)<D('2e-18')
        dt=now-begin;R=dt.sqrt();timepad=8*eps*max(D(1),abs(now))
        E=max(D('8e-15'),Ecache)+2*M*timepad+256*eps*(abs(T)+D('8e-15'))
        assert d>E and Dcoef>0 and base>0 and speed>0
        Plo=A*(d-E)**alpha;Phi=A*(d+M*dt+E)**alpha
        # All implemented cut exits are covered: |G|<=2e-20, or a
        # sign bracket <=8spacing. Enclose finite timestamp/libm perturbations
        # by E and outward pads, as in the existing conditional source proof.
        residual=D('2e-20');pad=4096*eps
        rlo=max(D(0),min(R,(Plo-residual)/(2*Dcoef*(base+speed*dt)))-16*eps*R)*(1-pad)
        rhi=min(R,max(D(0),(Phi+residual)/(2*Dcoef*base))+16*eps*R)*(1+pad)
        lower=upper=D(0)
        for x,w in flux:
            pay();v=(x+1)/2
            glo=Plo-2*rhi*v*Dcoef*(base+speed*(rhi*v)**2)
            ghi=Phi-2*rlo*v*Dcoef*(base+speed*(rlo*v)**2)
            lower+=speed*rlo*w/2*max(D(0),glo)
            upper+=speed*rhi*w/2*max(D(0),ghi)
        lower=max(D(0),lower*(1-pad));upper*=1+pad
        unit=units['cases'][key];rate,initialpart,pastpart,young,old_error,reference=map(B,unit['physical_values'])
        assert initialpart==pastpart==0 and lower<=young<=upper and abs(reference-T)<D('2e-18')
        uncertainty=(upper-lower)/2+128*eps*max(abs(lower),abs(upper))
        source_amount_error=dt*(old_error+uncertainty)
        assert source_amount_error<D('2e-15')
        assert unit['standalone_prefix_work']+unit['source_work']<=20000 and unit['trial']['seconds']<20
        cases.append(dict(paid_prefix=int(key.split('-')[1]),candidate_sha256=unit['candidate_sha256'],global_clock_upper=str(M),
            clock_recomputation_difference=str(tcheck-T),cut_root_age_interval=list(map(str,(rlo,rhi))),young_source_interval=list(map(str,(lower,upper))),
            actual_unchanged_young_source=str(young),proposed_source_amount_allowance_cm=str(source_amount_error)))
    assert len(cases)==9
    elapsed=time.monotonic()-started;assert elapsed<20
    return dict(cases=cases,work=work,seconds=elapsed)

def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='REFUSED21_TIGHT_YOUNG_CUT_ENCLOSURE_CONTRACT_QUALIFIED_IMPLEMENTATION_PENDING',profiles=profiles,
        contract='On a supported positive-cohort global clock envelope and original oldsupport/monotonicity/cache gates, bound all current-window source amplitudes by A*(d-E)^alpha and A*(d+M*dt+E)^alpha. Bound the exact cut with the weakest/strongest Darcy denominator, including implemented root residual/bracket exits. At each original positive frozen flux node, bound r*positivepart(G(r*v)) over that cut interval. Publish midpoint plus outward halfwidth ONLY if the original2e-15cm source-amount gate passes; otherwise retain exact original cut/quadrature and spent work. Use original complete source/row/CP/inventory gates. No claim of unmodified native rounding under a future enclosure.',
        limits='IndependentDecimal100raw42frames/source8/flux24and9unchanged literal source queries. Conditional arithmetic/library/frozenrule certificate, not formalIEEE/globalODE or a complete128trajectory. Bounds include current clock/reference/time/root residual allowances. No production young-source change in this block.',
        implementation_pending=True,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'cut-contract-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print('work',a['work'],'maximum_amount_allowance',max(D(c['proposed_source_amount_allowance_cm']) for c in a['cases']))
if __name__=='__main__':run()
