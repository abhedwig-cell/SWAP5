"""Independent frozen-rule clock/mean and young full-support interval contract.

Decimal100 arithmetic is independent of native source/cache code. These are
conditional fixed-rule/arithmetic bounds, not a formal IEEE/libm certificate.
"""
import json,time,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-diagnostic'
B=lambda s:D.from_float(float(s))

def load(p):return json.loads(Path(p).read_text())
def one(opt):
    start=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n
        assert work<=20000,'independent per-route work bound'
    r=load(RAW/(opt+'-result.json'));dump=load(RAW/(opt+'-frames.json'))
    assert r['trial']['seconds']<20 and dump['trial']['seconds']<20
    raw=[l.split() for l in dump['trial']['stdout'].splitlines()]
    begin,epoch,Mref,C,W=map(B,next(l[1:] for l in raw if l[0]=='ARRIVAL15_OWNER'))
    frames=[list(map(B,l[2:])) for l in raw if l[0]=='ARRIVAL15_FRAME']
    inp=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(inp[0].split()[1])
    ns=int(inp[1]);q=[tuple(map(B,l.split())) for l in inp[2:2+ns]]
    nf=int(inp[2+ns]);flux=[tuple(map(B,l.split())) for l in inp[3+ns:3+ns+nf]]
    assert len(frames)==29 and len(q)==8 and len(flux)==24
    diam=D(10);height=D(1);gamma=D(4)/diam*(1-C/height).sqrt()
    smax=B('2.129973435840454');alpha=B('.7873493975544719');normal=ts-B('.055')
    seed=gamma*smax/normal**alpha/Mref
    atoms=[(epoch,seed*(ts-frames[0][2])**alpha*frames[0][-2])]
    for t0,t1,th0,th1,w0,w1 in frames:
        pay()
        if w1==w0:continue
        for x,w in q:
            pay();u=(x+1)/2;gap=ts-th0+(th0-th1)*(1-u*u)
            atoms.append((t1-(t1-t0)*u*u,seed*(w1-w0)*w*u*gap**alpha))
    # All accepted positive roots are frozen before the query interval.
    # The exact divided difference of sqrt(age) is1/(sqrt(age)+sqrt(age-lag)).
    def frozen_mean(now,lag):
        total=D(0)
        for birth,c in atoms:
            pay();age=now-birth;assert age>=lag and age>0
            total+=c/(age.sqrt()+(age-lag).sqrt())
        return total
    lines=[l.split() for l in r['trial']['stdout'].splitlines()]
    sources=[]
    for l in lines:
        if l[0]=='ARRIVAL15_SOURCE':sources.append(dict(parameters=list(map(B,l[1:-1])),work_before_young=int(l[-1]),queries=[]))
        elif l[0]=='ARRIVAL15_CLOCK':sources[-1]['clock']=list(map(B,l[1:]))
        elif l[0]=='ARRIVAL15_COMPONENTS':sources[-1]['components']=list(map(B,l[1:4]))
        elif l[0]=='ARRIVAL15_CUT':sources[-1]['cut']=list(map(B,l[1:-1]))
        elif l[0]=='ARRIVAL15_MEAN_BEGIN':sources[-1]['queries'].append(dict(index=int(l[1]),root=B(l[2]),lag=B(l[3]),s=B(l[4]),before=int(l[5])))
        elif l[0]=='ARRIVAL15_MEAN_END':sources[-1]['queries'][-1].update(valid=l[2]=='T',status=int(l[3]),work=int(l[4]),after=int(l[5]))
        elif l[0]=='ARRIVAL15_H':sources[-1]['queries'][-1].update(mu=B(l[2]),mu_error=B(l[3]),H=B(l[4]),final=int(l[5]))
    assert len(sources)==2
    eps=D(2)**-52;rows=[]
    for si,s in enumerate(sources):
        now,dt,wet,oldwet,A,a,Dcoef,speed=s['parameters'];assert a==alpha and now-begin==dt
        T,Terr,meanlo,derivlo,derivup,M,meanerr=s['clock']
        d0=ts-frames[-1][3];Bnew=seed*speed*d0**alpha
        oldlo=frozen_mean(now,D(0));oldup=frozen_mean(begin,D(0));seed_sum=D(0);p1=D(0)
        for x,w in q:
            pay();v=(x+1)/2;v2=v*v;seed_sum+=w*v2
            p1+=w*v2*(D('1.5')*v2**alpha-alpha*(1-v2)*v2**(alpha-1))
        assert p1>0
        independent_lo=oldlo+D(2)/3*Bnew*dt.sqrt()*p1
        independent_up=oldup+D('1.5')*Bnew*dt.sqrt()*seed_sum
        arithmetic=512*eps*max(independent_up,M)
        assert meanlo<=independent_lo+arithmetic and M>=independent_up-arithmetic
        # Every chronological mean is between these bounds: frozen positive
        # sqrt derivatives decrease; pending Q is positive and decreasing.
        def exact_mean(root):
            lag=min(dt,root*root);ss=lag/dt
            total=frozen_mean(now,lag);part=D(0)
            for x,w in q:
                pay();v=(x+1)/2;qq=1-v*v
                if ss==0:ratio=D('1.5')-alpha*qq/(v*v)
                elif ss==1:ratio=D(1)
                else:ratio=(1-(1-ss)**D('1.5')*(1+ss*qq/(v*v))**alpha)/ss
                part+=w*v**(2+2*alpha)*ratio
            return total+Bnew*dt.sqrt()*part
        native_differences=[]
        cut=dt.sqrt();F=D(0);young=D(0)
        for qi,(x,w) in enumerate(flux):
            pay();xx=(x+1)/2;den=xx*xx+(1-xx)**2;f=xx*xx/den;jac=2*xx*(1-xx)/den**2
            # Evaluate each mean ONCE, for the actual native root-age input.
            # Missing native nodes use the same fixed-rule double mapping;
            # the integral measure below is independently computed inDecimal.
            xf=(float(x)+1)/2;df=xf*xf+(1-xf)**2
            u=D.from_float(math.sqrt(float(dt))*xf*xf/df)
            if qi<len(s['queries']):assert u==s['queries'][qi]['root']
            mu=exact_mean(u);assert independent_lo-arithmetic<=mu<=independent_up+arithmetic
            if qi<len(s['queries']) and s['queries'][qi]['valid']:
                query=s['queries'][qi];difference=abs(mu-query['mu']);native_differences.append(difference)
                assert difference<=query['mu_error']+arithmetic
            H=A*mu**alpha-2*Dcoef*speed*u**(3-2*alpha);assert H>0
            F+=w/2*f**(2*alpha)*jac
            young+=speed*cut*w/2*jac*u**(2*alpha)*H
        lower_mu=max(D(0),meanlo-meanerr-arithmetic);upper_mu=M+meanerr+arithmetic
        Hmin=A*lower_mu**alpha-2*Dcoef*speed*dt**((3-2*alpha)/2)
        assert Hmin>0 and s['cut'][1]>0
        continuous=D(1)/(2*alpha+1)
        lower=speed*dt**(alpha+D('.5'))*Hmin*min(F,continuous)*(1-2048*eps)
        upper=speed*dt**(alpha+D('.5'))*A*upper_mu**alpha*max(F,continuous)*(1+2048*eps)
        assert 0<lower<young<upper
        midpoint=(lower+upper)/2;error=(upper-lower)/2
        amount=dt*(s['components'][2]+error+128*eps*(abs(Dcoef*wet*wet/2)+sum(map(abs,s['components'][:2]))+abs(midpoint)))
        assert amount<D('2e-15')
        rows.append(dict(end_day=str(now),dt=str(dt),work_before_young=s['work_before_young'],queried_means=len(s['queries']),valid_means=sum(v['valid'] for v in s['queries']),
            native_last_query=s['queries'][-1],native_mean_max_difference=str(max(native_differences)),
            independent_clock_mean_lower=str(independent_lo),independent_clock_mean_upper=str(independent_up),
            native_mean_lower=str(meanlo),native_mean_upper=str(M),positive_support_margin=str(Hmin),
            actual_full_young_rule_rate=str(young),quadrature_measure=str(F),continuous_measure=str(continuous),
            proposed_young_interval=list(map(str,(lower,upper))),proposed_midpoint=str(midpoint),proposed_error=str(error),combined_source_error_amount_cm=str(amount)))
    assert rows[0]['queried_means']==24 and rows[1]['queried_means']==17 and rows[1]['valid_means']==16
    assert rows[1]['native_last_query']['status']==2 and rows[1]['native_last_query']['after']==1773
    # Header-reported source work1773 exhausts the remaining local allowance:
    # the caller's physical proposal total is20001, not a fresh20000/source.
    assert 'FMR_SOURCE        20001           0 grown-young-cut' in r['trial']['stdout']
    elapsed=time.monotonic()-start;assert elapsed<20
    # Decimal-containing diagnostics are serialized exactly as decimal strings.
    for row in rows:
        row['native_last_query']={k:str(v) if isinstance(v,D) else v for k,v in row['native_last_query'].items()}
    return dict(cases=rows,work=work,seconds=elapsed,initial_owner_sha256=r['initial_owner_sha256'],capture_sha256=r['capture_sha256'])

def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    r=dict(status='ARRIVAL15_FULL_YOUNG_INTERVAL_CONTRACT_INDEPENDENTLY_QUALIFIED',profiles=profiles,
        diagnosis='First measured source884workbeforeyoung completes24means; second1129beforeyoung completes16means and refuses17th with19paid mean operations, localwork1773andglobal20001. Both fullsupports already provenpositive.',
        contract='Only policy2 and previously proven wholepositive young support: bound the entire physical/frozen-rule young integral by mean_lower/upper with uniform mean uncertainty. Use positive mapped-rule measure and continuous measure bounds. Retain midpoint and full outward uncertainty; retain original final2e-15amount gate, global paid work, context/source/bracket/phase gates. Unsupported/nonfinite/too-wide bounds fall through original integration with work already spent. No artificial cut or event.',
        strict_root='Source uncertainty must propagate through existing residual_error. Every strict bracket sign, adjacent-time certificate and final native event remains required. If uncertainty prevents a strict sign or proof, fall through/refuse within remaining work; no root or acceptance inferred from this contract.',
        oracle='Independent Decimal100 exact frozen8-rule sqrt divided differences and pending affine-source mean, full24mapped positive flux rule for BOTH actual source points including the7not reached natively; endpoint derivative/monotoneQ proof bounds all lags. Conditional fixed-rule/library/basic-roundoff proof; no IEEE/globalODE qualification.',
        implementation_pending=True,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);print('independentwork',a['work'],'source_amounts',[x['combined_source_error_amount_cm'] for x in a['cases']])

if __name__=='__main__':run()
