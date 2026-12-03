"""Chronological clock and material-birth transport diagnostics on existing native histories."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from audit_science03_history_prefix_functional import B,load,rows
ROOT=PREVIOUS.parent;RAW=ROOT/'history-past-capture'
def profile(r,n):
    started=time.monotonic();rec=r['runs'][str(n)];t=rec['trial'];work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    with localcontext() as ctx:
        ctx.prec=100;base,epoch,M,C,Tnative=map(B,rows(t,'PREFIX_OWNER')[0]);ts,tr,smax,alpha,height,diam,wall=map(B,rows(t,'PREFIX_CONFIG')[0])
        f=[list(map(B,x[3:])) for x in rows(t,'PREFIX_FRAME')];lines=Path(t['argv'][1]).read_text().splitlines();q=[tuple(map(B,l.split())) for l in lines[2:2+int(lines[1])]]
        gamma=4*wall/diam*(1-C/height).sqrt();normal=ts-tr;coef=gamma*smax/normal**alpha/M
        initial=gamma*smax*((ts-f[0][2])/normal)**alpha*f[0][8]/M;pay()
        assert epoch==0 and base==B(1+3*2**-19)
        seed_slope=initial/(2*(1-epoch).sqrt());total_slope=seed_slope;prepared=[];min_Q=None;front=[]
        for frame in f:
            pay();a,b,th0,th1,c0,c1,l0,l1,w0,w1=frame;assert c0==c1==C and l0==l1==0 and b>a and w1>=w0
            width=w1-w0;span=b-a;terms=[];qa=qb=post=D(0)
            if width:
                assert a>=1;d0=ts-th0;delta=th0-th1;assert d0>0
                for x,w in q:
                    pay();u=(x+1)/2;v=1-u*u;z=d0+delta*v;assert z>0
                    Qmin=min(D('1.5')*d0,D('1.5')*d0+(D('1.5')+alpha)*delta*v)
                    assert Qmin>0;min_Q=Qmin if min_Q is None else min(min_Q,Qmin)
                    amp=coef*width*w*u*z**alpha;age=span*u*u;terms.append((amp,age,u,w,v))
                    qa+=w*u*u*D('1.5')*d0**alpha
                    qb+=w*u*u*(D('1.5')*z**alpha+alpha*delta*v*z**(alpha-1));post+=w*z**alpha/2
                total_slope+=coef*width/span.sqrt()*max(qa,qb,post)
                front.append((a,b,w0,w1))
            prepared.append((frame,terms))
        out=[];paid=0
        for k,row in enumerate(rows(t,'PREFIX_PAST_QUERY')):
            index=int(row[0]);day,native,error,lower=map(B,row[1:5]);fee,total,status=map(int,row[5:8]);valid=row[8]
            assert index==k and status==1 and valid=='T';paid+=fee;assert paid==total<=20000
            born=D(0)
            for frame,terms in prepared:
                a,b,th0,th1,c0,c1,l0,l1,w0,w1=frame
                if day<=a:break
                if not terms:continue
                if day>=b:
                    for amp,age,u,w,v in terms:pay();born+=amp*(day-b+age).sqrt()
                else:
                    elapsed=day-a;fraction=elapsed/(b-a);width=(w1-w0)*fraction;d0=ts-th0;delta=th0-th1
                    for _,_,u,w,v in terms:
                        pay();z=d0+delta*fraction*v;assert z>0
                        born+=coef*width*w*u*z**alpha*(elapsed*u*u).sqrt()
            inherited=initial*(day-epoch).sqrt();value=inherited+born
            assert abs(native-value)<=error+D('1e-75')
            out.append(dict(day=str(day),born_reference=str(born),reference=str(value),native_value=str(native),native_error=str(error),cumulative_work=paid))
        assert len(out)==49 and paid==int(rows(t,'PREFIX_READ_ONLY_PASS')[0][0])
        assert all(D(b['born_reference'])>=D(a['born_reference']) for a,b in zip(out,out[1:]))
        assert abs(D(out[-1]['reference'])-Tnative)<=B(rows(t,'PREFIX_PAST_QUERY')[-1][3])+D('1e-75')
        slope_guarded=total_slope*(1+D('1e-70'))
    seconds=time.monotonic()-started;assert seconds<20
    return dict(steps=n,curve=out,front=[[str(x) for x in a] for a in front],initial_amplitude=str(initial),
        clock_global_slope_upper=str(slope_guarded),minimum_partial_Q=str(min_Q),independent_operations=work,native_paid_work=paid,seconds=seconds)
def compare(a,b):
    started=time.monotonic();work=0
    with localcontext() as ctx:
        ctx.prec=100;assert a['initial_amplitude']==b['initial_amplitude'];upper=lower=D(0)
        for x,y in zip(a['curve'],b['curve']):
            assert x['day']==y['day'];lower=max(lower,abs(D(x['born_reference'])-D(y['born_reference'])))
        for k in range(48):
            x0,x1=a['curve'][k:k+2];y0,y1=b['curve'][k:k+2]
            # Their common initial inherited root cancels at every same day.
            # Every born contribution is continuous and nondecreasing by the
            # positive partial-Q proof and positive frozen-root derivatives.
            upper=max(upper,D(x1['born_reference'])-D(y0['born_reference']),D(y1['born_reference'])-D(x0['born_reference']))
        upper+=D('4e-75');assert upper>=lower
        fa=[tuple(map(D,x)) for x in a['front']];fb=[tuple(map(D,x)) for x in b['front']]
        w0=fa[0][2];assert w0==fb[0][2];end=min(fa[-1][3],fb[-1][3]);unmatched=abs(fa[-1][3]-fb[-1][3])
        knots=sorted({w0,end,*[v for f in fa+fb for v in f[2:] if w0<=v<=end]});delta=D(0);witness=None
        def birth(front,z):
            nonlocal work
            for ta,tb,wa,wb in front:
                work+=1;assert work<=20000
                if wa<=z<=wb:return ta+(tb-ta)*(z-wa)/(wb-wa)
            raise AssertionError('uncovered common wall')
        for z in knots:
            x=birth(fa,z);y=birth(fb,z)
            if abs(x-y)>delta:delta=abs(x-y);witness=dict(z=str(z),from_birth=str(x),to_birth=str(y))
        L=min(D(a['clock_global_slope_upper']),D(b['clock_global_slope_upper']))
        delta_upper=delta+D('1e-75');birth_reference=upper+L*delta_upper+D('4e-75')
        result=dict(from_steps=a['steps'],to_steps=b['steps'],past_clock_sample_lower=str(max(D(0),lower-D('2e-75'))),past_clock_uniform_upper=str(upper),
            common_new_wall_begin=str(w0),common_new_wall_end=str(end),unmatched_wall_height=str(unmatched),
            birth_time_uniform_error_days=str(delta_upper),birth_time_observed_extremum_days=str(delta),birth_time_witness=witness,clock_lipschitz_upper=str(L),
            common_wall_birth_reference_error_upper=str(birth_reference),transport_operations=work)
    assert time.monotonic()-started<20;return result
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));future=load(ROOT/'history-prefix-capture'/(opt+'-result.json'));assert r['all_native_roundtrips_exact']
        for n in (16,32,64,128):assert r['runs'][str(n)]['input_sha256']==future['runs'][str(n)]['input_sha256']
        p=[profile(r,n) for n in (16,32,64,128)];profiles[opt]=dict(profiles=p,comparisons=[compare(a,b) for a,b in zip(p,p[1:])])
    assert profiles['O0']['comparisons']==profiles['O2']['comparisons']
    for a,b in zip(profiles['O0']['profiles'],profiles['O2']['profiles']):assert a['curve']==b['curve'] and a['front']==b['front']
    # Exact rational positive-root counterexample: equal amplitude, clock and
    # first derivative do not determine the future function.
    with localcontext() as c:
        c.prec=100;scale=D(2)**-20;ma=[(7*scale,D(1)),(2*scale,D(16))];mb=[(2*scale,D('.25')),(7*scale,D(4))]
        assert sum(a for a,b in ma)==sum(a for a,b in mb)==9*scale
        assert sum(a*b.sqrt() for a,b in ma)==sum(a*b.sqrt() for a,b in mb)==15*scale
        assert sum(a/(2*b.sqrt()) for a,b in ma)==sum(a/(2*b.sqrt()) for a,b in mb)==D('3.75')*scale
        gap=abs(sum(a*(b+1).sqrt() for a,b in ma)-sum(a*(b+1).sqrt() for a,b in mb));assert gap>D('1e-8')
    result=dict(status='PAST_CLOCK_AND_COMMON_WALL_BIRTH_TRANSPORT_DIAGNOSTICS_BOUNDED_O0_O2',profiles=profiles,
        exact_moment_counterexample=dict(ages_A=['1','16'],weights_A=['7*2^-20','2*2^-20'],ages_B=['0.25','4'],weights_B=['2*2^-20','7*2^-20'],
            equal_total_amplitude='9*2^-20',equal_current_clock='15*2^-20',equal_current_derivative='3.75*2^-20',future_day1_clock_difference=str(gap)),
        mathematical_scope='Conditional Decimal100 with explicit guards, exact affine inverse-front extrema at union breakpoints, monotone born-clock rectangle bounds, and global clock derivative bound. Not a formal IEEE/libm certificate.',
        scope='Diagnostic vector for actual common active prefixes, not a scalar temporal acceptance metric. Unmatched wall and future max-law flux sensitivity still need their own physical bounds. No cache binding across owners, stock/clock averaging or new state publication.',
        production_changed=False,model_period_invocations=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print(profiles['O0']['comparisons'])
if __name__=='__main__':run()
