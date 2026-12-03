"""Independent physical-history/source oracle under the original work budget."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_arrival_cold import sealed
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'two-sided-native20'

def load(p):return json.loads(Path(p).read_text())
def run():
    started=time.perf_counter();fixture=load(RAW/'fixture.json');profiles={}
    baseline=json.loads(sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-result.json'))
    input_text=sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-input.txt').decode().splitlines()
    table={}
    for line in baseline['runs'][0]['stdout'].splitlines():
        t=line.split()
        if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':table[int(t[1])]=t[4:]
    for opt in ('O0','O2'):
        rn=load(RAW/(opt+'-result.json'))['native'];assert rn['returncode']==0 and rn['seconds']<20
        lines=[l.split() for l in rn['stdout'].splitlines() if l.strip()]
        assert lines[-1]==['TWO_SIDED_NATIVE_GUARDS_PASS','139','1963']
        rows=[t for t in lines if t[0]=='TWO_SIDED_NATIVE'];assert len(rows)==6
        assert [int(t[2]) for t in rows]==[395,139,139,395,139,139]
        assert all(max(map(int,t[3:5]))<=64 and int(t[5])==24 for t in rows)
        profiles[opt]=rows
    assert profiles['O0']==profiles['O2']
    with localcontext() as ctx:
        ctx.prec=100;B=lambda v:D.from_float(float(v));alpha=B(.7873493975544719)
        power=lambda z:(z.ln()*alpha).exp() if z else D(0)
        ts=B(.405);tr=B(.055);diam=B(10);C=B(.05);matrix=B(.95)
        smax=B(2.129973435840454);gamma=4/diam*(1-C).sqrt();A=gamma*smax/power(ts-tr);dc=8*B(1.5)/diam**2
        source_rule=[tuple(map(B,l.split())) for l in input_text[2:10]]
        flux_rule=[tuple(map(B,l.split())) for l in input_text[11:35]]
        frames={idx:list(map(B,f)) for idx,f in table.items()}
        first=frames[1];last=frames[29];day=D(fixture['cases'][0]['day']);work=0;queries=0
        def charge(n=1):
            nonlocal work
            work+=n
            assert work<=20000,('independent source oracle budget',work)
        atoms={}
        for idx,f in frames.items():
            begin,end,t0,t1,_,_,w0,w1=f;parts=[]
            if w1>w0:
                for x,w in source_rule:
                    charge();u=(x+1)/2;deficit=ts-t0+(t0-t1)*(1-u*u)
                    parts.append((gamma*smax*power(deficit/(ts-tr))*(w1-w0)*w*u/matrix,(end-begin)*u*u))
            atoms[idx]=parts
        inherited=gamma*smax*power((ts-first[2])/(ts-tr))*first[6]/matrix
        def history(q):
            nonlocal queries
            queries+=1;charge();value=inherited*q.sqrt()
            for idx,f in frames.items():
                charge();begin,end,t0,t1,_,_,w0,w1=f
                if q<=begin:break
                if not atoms[idx]:continue
                if q>=end:
                    for amplitude,age in atoms[idx]:charge();value+=amplitude*(q-end+age).sqrt()
                else:
                    fraction=(q-begin)/(end-begin);width=(w1-w0)*fraction
                    for x,w in source_rule:
                        charge();u=(x+1)/2;deficit=ts-t0+(t0-t1)*fraction*(1-u*u)
                        amplitude=gamma*smax*power(deficit/(ts-tr))*width*w*u/matrix
                        value+=amplitude*((q-begin)*u*u).sqrt()
            return value
        # Reconstruct the present partial frame independently, not using the
        # native cache/reference result or derivative-bound midpoint.
        case=fixture['cases'][0];p=list(map(B,case['parameters']))
        newwet=frames[case['frame']][7]+p[8];dt=day-last[1]
        Tnow=history(day)
        for x,w in source_rule:
            charge();u=(x+1)/2;deficit=(ts-last[3])*u*u
            Tnow+=gamma*smax*power(deficit/(ts-tr))*(newwet-last[7])*w*u/matrix*(dt*u*u).sqrt()
        oracle=[]
        for idx in (25,27,29):
            f=frames[idx];begin,end,_,_,_,_,w0,w1=f;v=(w1-w0)/(end-begin);tau=day-end;base=newwet-w1
            a=tau.sqrt();b=(day-begin).sqrt();cut_calls=0
            def G(u):
                nonlocal cut_calls
                cut_calls+=1;charge();birth=max(begin,min(end,day-u*u));gap=Tnow-history(birth)
                assert gap>0
                return A*power(gap)-2*u*dc*(base+v*(u*u-tau))
            fl=G(a);fh=G(b);iterations=0
            if fl<=0:root=a
            elif fh>=0:root=b
            else:
                lo=a;hi=b
                for iterations in range(1,65):
                    mid=(lo+hi)/2;fm=G(mid)
                    if abs(fm)<=D('2e-20'):root=mid;break
                    radicand=fm*fm-fl*fh;point=mid+(mid-lo)*fm/radicand.sqrt()
                    if not lo<point<hi:point=mid
                    fp=G(point) if point!=mid else fm
                    if abs(fp)<=D('2e-20'):root=point;break
                    if fm*fp<0:
                        if mid<point:lo=mid;fl=fm;hi=point;fh=fp
                        else:lo=point;fl=fp;hi=mid;fh=fm
                    elif fl*fp<0:hi=point;fh=fp
                    else:lo=point;fl=fp
                else:raise AssertionError('independent cut limit')
            amount=D(0)
            for x,w in flux_rule:
                charge();u=a+(root-a)*(x+1)/2
                amount+=v*(root-a)*w/2*max(G(u),D(0))
            oracle.append(dict(frame=idx,rate=str(amount),cut=str(root),iterations=iterations,source_calls=cut_calls))
        comparisons=[]
        for case,row in zip(fixture['cases'],profiles['O0']):
            truth=D(next(x['rate'] for x in oracle if x['frame']==case['frame']))
            mid=B(row[6]);error=B(row[7]);lower=B(row[8]);upper=B(row[9])
            assert lower<=truth<=upper and abs(truth-mid)<=error,(case,truth,row)
            # Also compare with the separately derived ideal finite box bound.
            old=case['conditional'];assert lower<=D(old['lower_rate']) and upper>=D(old['upper_rate'])
            comparisons.append(dict(id=case['id'],route=case['route'],frame=case['frame'],native_midpoint=row[6],
                native_error=row[7],independent_rate=str(truth),difference=str(abs(truth-mid)),
                integrated_error_cm=str(B(case['parameters'][10])*error)))
        assert work<=20000
    elapsed=time.perf_counter()-started;assert elapsed<20
    result=dict(status='TWO_SIDED_NATIVE_ENCLOSURES_AND_GUARDS_PASS_INDEPENDENT_PHYSICAL_HISTORY_POSITIVE_RULE',
        native_profiles=profiles,oracle=dict(precision=100,work=work,reference_queries=queries,supports=oracle,
            current_reference=str(Tnow),physical_identity='Same original S7history/rule/native point, rebuilt from physical equations. Full/half numeric context variants have identical physical inputs; one shared immutable independent oracle suffices.'),comparisons=comparisons,seconds=elapsed,
        scope='Three-source native arithmetic closure, six captured supports, no source/runtime dispatch. O0checked/trapped and O2exact. IndependentDecimal100 original positive source8history, fresh present affine partial frame, independently safeguarded<=64cutiterations and actual positive24rule. Actual oracle source/frame/root/node work counted once and bounded20000; native wholeunit1963 includes guards and remains separate, no work pooling.',
        limitations='Finite scientific comparisons and conditional real128/basic/library bounds, not formal IEEE/libm/global quadrature validation. Caller physical L/M/E certificate remains mandatory. Independent oracle cut uses original2e-20residual criterion already widened by native enclosure; it is not an exact continuum integral claim. Native source-policy/locator integration, per-cell inventory/rollback/native/fullFMR and original applications remain unqualified.',
        next='Wire the explicit primitive only in a native source seam with context-owned physical bounds and outward current-plus-raw-birth/time error. Compare original raw sources and same source/receipt/error guards before retrying the selected locator; retain original uncertain-sign refusal as control.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],work,queries,elapsed)

if __name__=='__main__':run()
