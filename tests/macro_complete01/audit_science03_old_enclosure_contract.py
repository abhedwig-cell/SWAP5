"""Independent all-old cohort enclosure on24literal full/half21source points."""
import json,time,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement21-half-reference-diagnostic';B=lambda s:D.from_float(float(s))
def load(p):return json.loads(Path(p).read_text())
def bits(v):return struct.pack('>d',float(v)).hex().upper()
def one(opt):
    started=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    diag=load(RAW/(opt+'-result.json'));decoded=load(RAW/(opt+'-frames.json'))
    records={};current=None
    for line in diag['trial']['stderr'].splitlines():
        l=line.split()
        if not l:continue
        if l[0]=='REFINE21_CANDIDATE_BEGIN':current=dict(begin=l[1],now=l[2],head=l[7])
        elif l[0]=='REFINE21_BUILDER_END':current['prefix']=l[1]
        elif l[0]=='REFINE21_CUT_BOX':
            key='point-'+current['prefix']+'-'+bits(current['begin'])+'-'+bits(current['now'])
            records[key]=dict(current,M=B(l[2]))
    text=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(text[0].split()[1])
    n=int(text[1]);q=[tuple(map(B,l.split())) for l in text[2:2+n]]
    nf=int(text[2+n]);flux=[tuple(map(B,l.split())) for l in text[3+n:3+n+nf]]
    eps=D(2)**-52;cases=[]
    for key,record in sorted(records.items()):
        capture=Path(diag['folder'])/(key+'.parameters.txt')
        h,hp,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef,base,T,Lold,Lnew,Lmax,Ecache,speed,H,diam,C,Mref,K,shape,parallel,smax=map(B,capture.read_text().split())
        frames=[list(map(B,l.split()[2:])) for l in decoded['runs'][key+'.macro']['trial']['stdout'].splitlines() if l.lstrip().startswith('ARRIVAL15_FRAME')]
        positive=[f for f in frames if f[-1]>f[-2]];assert frames[0][2]==frames[0][3] and frames[0][-2]==frames[0][-1]
        initial=A/Mref*(ts-frames[0][2])**alpha*frames[0][-2];accum=D(0)
        for t0,t1,th0,th1,w0,w1 in positive:
            pay();span=t1-t0;width=w1-w0;def0=ts-th0;def1=ts-th1;delta=def1-def0;qa=qb=post=D(0)
            assert min(def0,def1)>0
            for x,w in q:
                pay();u=(x+1)/2;v=u*u;z=def0+delta*(1-v)
                qa+=w*v*D('1.5')*def0**alpha
                qb+=w*v*(D('1.5')*z**alpha+alpha*delta*(1-v)*z**(alpha-1))
                post+=w/2*max(def0,def1)**alpha
            assert min(qa,qb)>0
            accum+=A/Mref*width/span.sqrt()*max(qa,qb,post)
        exactM=accum+initial/(2*(min(f[0] for f in positive)-frames[0][0]).sqrt());M=record['M']
        assert exactM<M,'native supported envelope must bound independent exact derivative'
        dt=now-begin;timepad=8*eps*max(D(1),abs(now));E=D('8e-15')+2*M*timepad+256*eps*(abs(T)+D('8e-15'))
        inherited=A*(d+T+E)**alpha/(2*(now-frames[0][0]-timepad).sqrt())
        minDarcy=Dcoef*(hp-h-frames[0][-1])-512*eps*Dcoef*(abs(hp)+abs(h)+abs(frames[0][-1]))
        assert inherited<minDarcy,'this shortcut requires separately certified zero inherited excess'
        W=sum(w for x,w in flux);WX=sum(w*x for x,w in flux)
        Qfac=max(D(1),(W+abs(WX))/2)*(1+512*eps)
        amount=error=D(0);boxed=[];zeros=0
        for t0,t1,th0,th1,w0,w1 in positive[:-1]:
            pay();extent=w1-w0;v=extent/(t1-t0);tau=now-t1;oldbase=hp-w1-h;xmin=tau-timepad
            base0=oldbase-2*v*timepad-256*eps*(abs(hp)+abs(h)+abs(w1));q0=base0-v*tau
            a0=M*v*(2*alpha-3);b0=M*q0*(2*alpha-1)-3*(d+E)*v;c0=-(d+E)*q0
            assert xmin>0 and q0>256*eps*(abs(base0)+abs(v*tau)) and a0<0 and b0<0 and c0<0
            ratio=A*(d+E+M*xmin)**alpha/(2*xmin.sqrt()*Dcoef*(base0+v*(xmin-tau)))*(1+512*eps)
            if ratio<1-512*eps:zeros+=1;continue
            pay();measure=extent+2*v*timepad
            Dmax=Dcoef*(oldbase+extent+2*v*timepad+256*eps*(abs(hp)+abs(h)+abs(w1)))
            upper=measure*(ratio-1)*Dmax*Qfac*(1+512*eps)
            assert upper>=0
            midpoint=upper/2;allowance=midpoint*(1+256*eps)
            amount+=midpoint;error+=allowance+128*eps*abs(amount)
            boxed.append(dict(end_day=str(t1),ratio_upper=str(ratio),source_upper=str(upper)))
        assert dt*(error+D('2e-15'))<D('2e-15')
        cases.append(dict(key=key,candidate_sha256=decoded['runs'][key+'.macro']['input_sha256'],
            inherited_Darcy_margin=str(minDarcy-inherited),native_global_clock_upper=str(M),exact_clock_upper=str(exactM),
            zero_cohorts=zeros,boxed_cohorts=boxed,old_midpoint=str(amount),old_error=str(error),old_source_amount_error=str(dt*error)))
    assert len(cases)==24
    elapsed=time.monotonic()-started;assert elapsed<20
    return dict(cases=cases,work=work,seconds=elapsed)
def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='ALL_OLD_ENCLOSURE_BEFORE_COLD_REFERENCE_CONTRACT_24POINTS_PASS_IMPLEMENTATION_PENDING',profiles=profiles,
        contract='Supported paid global clock and separately certified inheritedzeroexcess. Scan every positive oldcohort: existing monotone Phi/Darcy ratio certificate gives exactzero or existing positive-quadrature upperbound gives midpoint+allowance. Publish scratch sums ONLY if every cohort supported and accumulated original source-amount gate passes. On unsupported/nonfinite/wide proofs publish no partial contribution, retain spentwork and original refinedperbirth/integrated fallback; exhaustedbudget stays refusal. No source defaults/state/codec/caps/tolerance changes.',
        limits='IndependentDecimal10024literal captured full/half points and actual source8/flux24. Native clock envelope independently checked against exact partial-Q/frozen derivative bound. Conditional arithmetic/frozenrule certificate, not formalIEEE/globalODE. No final failedoldsource candidate captured; next host test must cover it. Positive midpoint is an enclosure, not proof of exact positive physical excess.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'old-enclosure-contract.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print('work',a['work'],'maximum_old_amount_error',max(D(c['old_source_amount_error']) for c in a['cases']))
if __name__=='__main__':run()
