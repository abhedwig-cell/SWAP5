"""Exact rational pooled mass/contact oracle for actual binary64 endpoint inputs."""
import json,time
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from run_science03 import sha
from run_science03_pooled_contact_path import RAW

def load(p):return json.loads(Path(p).read_text())
def exact(x):return F.from_float(float(x))
def decimal(x):return D(x.numerator)/D(x.denominator)

def assess(r):
    t=r['trial'];assert t['returncode']==0 and t['seconds']<20
    lines=t['stdout'].splitlines();sections=[];current=None
    for line in lines:
        x=line.split()
        if not x:continue
        if x[0]=='PATH_CASE':
            current=dict(case=int(x[1]),n=int(x[2]),rows=[]);sections.append(current)
        elif current is not None:current['rows'].append(x)
    out=[]
    for case,selected in zip(sections,r['selection']):
        start=time.monotonic();work=0
        def pay():
            nonlocal work
            work+=1;assert work<=20000
        with localcontext() as ctx:
            ctx.prec=100;n=case['n']
            h,c0,c1,w0,w1=[[exact(x) for x in selected[key]] for key in ('height','capacity_begin','capacity_end','water_begin','water_end')]
            assert n==len(h);C0=[sum(c0[i:],F(0)) for i in range(n)]+[F(0)]
            C1=[sum(c1[i:],F(0)) for i in range(n)]+[F(0)];W0=sum(w0,F(0));W1=sum(w1,F(0))
            cuts={F(0),F(1)}
            for a,b in zip(C0,C1):
                pay();d0=W0-a;d1=W1-b
                if d0*d1<0:cuts.add(d0/(d0-d1))
            cuts=sorted(cuts)
            build=next(x for x in case['rows'] if x[0]=='PATH_BUILD')
            assert build[1:3]==['T','1'] and int(build[4])==len(cuts)-1
            def at(node,f):
                pay();i=node-1;cap=c0[i]*(1-f)+c1[i]*f
                remaining=W0*(1-f)+W1*f-C0[i+1]*(1-f)-C1[i+1]*f
                water=min(cap,max(F(0),remaining));z=h[i]*water/cap if cap else F(0)
                return cap,water,z
            maximum=D(0);ledger={};intervals=[];crossings=[];queries=0;windows=0
            def check(native,truth):
                nonlocal maximum
                err=abs(D(native)-decimal(truth));maximum=max(maximum,err)
                assert err<=D('2e-32')*max(D(1),abs(decimal(truth))), (case['case'],native,str(truth),str(err))
            for x in case['rows']:
                if x[0]=='PATH_INPUT':
                    i=int(x[1])-1
                    assert list(map(exact,x[2:]))==[h[i],c0[i],c1[i],w0[i],w1[i]]
                elif x[0]=='PATH_POINT_COEFFICIENTS':
                    pay();i=int(x[1])-1;truths=(W0-C0[i+1],W1-W0-(C1[i+1]-C0[i+1]),c0[i],c1[i]-c0[i])
                    assert D(x[6])>=0
                    for val,truth in zip(x[2:6],truths):
                        check(val,truth);assert abs(D(val)-decimal(truth))<=D(x[6])+D('1e-35')
                elif x[0]=='PATH_QUERY':
                    j,i=map(int,x[1:3]);fraction=F(j,8);check(x[3],fraction)
                    values=at(i,fraction)
                    for val,truth in zip(x[4:7],values):check(val,truth)
                    ledger[j]=ledger.get(j,F(0))+values[1];queries+=1
                    if selected['label']=='sub_binary64_domain_sum_pocket' and i==1:
                        assert D(x[5])>0 and D(x[6])>0
                elif x[0]=='PATH_INTERVAL':
                    index,node,direction=map(int,x[1:4]);a,b=cuts[index-1:index+1]
                    za=at(node,a)[2];zb=at(node,b)[2]
                    assert direction==((zb>za)-(zb<za))
                    for val,truth in zip(x[4:8],(a,b,za,zb)):check(val,truth)
                    intervals.append(dict(index=index,node=node,direction=direction,left=str(a),right=str(b),zleft=str(za),zright=str(zb)))
                elif x[0]=='PATH_POINT_WINDOW':
                    pay();node,j=map(int,x[1:3]);i=node-1;z=h[i]*F(j,4);end=F(D(x[4]));check(x[3],z)
                    g0=W0-C0[i+1]-z/h[i]*c0[i]
                    slope=W1-W0-(C1[i+1]-C0[i+1])-z/h[i]*(c1[i]-c0[i])
                    g1=g0+slope*end
                    a=b=F(0);wet=False
                    if c0[i]>0 and max(g0,g1)>0:
                        a=F(0) if g0>0 else -g0/slope
                        b=end if g1>0 else -g0/slope;wet=b>a
                    check(x[5],a);check(x[6],b);assert (x[7]=='T')==wet
                    windows+=1
                elif x[0]=='PATH_CROSSING':
                    index,node=map(int,x[1:3]);a,b=cuts[index-1:index+1];i=node-1
                    z=(at(node,a)[2]+at(node,b)[2])/2;check(x[3],z)
                    denom=h[i]*(W1-W0-(C1[i+1]-C0[i+1]))-z*(c1[i]-c0[i])
                    assert denom!=0
                    f=(z*c0[i]-h[i]*(W0-C0[i+1]))/denom
                    assert a<=f<=b;check(x[4],f);check(x[5],1+f)
                    crossings.append(dict(interval=index,node=node,height=str(z),fraction=str(f),day=str(1+f)))
            assert queries==9*n
            assert windows==8*n
            for j,total in ledger.items():assert total==(1-F(j,8))*W0+F(j,8)*W1
            control=next(x for x in case['rows'] if x[0]=='PATH_CONTROL')
            paid,refusal,retry=map(int,control[1:]);assert paid<=20000 and refusal==2 and retry<=20000
            out.append(dict(label=selected['label'],nodes=n,intervals=intervals,crossings=crossings,
                direct_point_windows=windows,native_profile_work=paid,native_refusal_work=refusal,native_separate_retry_work=retry,independent_operations=work,
                maximum_real128_absolute_difference=str(maximum),endpoint_actual_water_change_cm=str(W1-W0)))
        assert time.monotonic()-start<20
    assert len(out)==len(r['selection']) and 'POOLED_CONTACT_PATH_PASS' in t['stdout']
    assert 'PATH_TOPOLOGY_REFUSAL' in t['stdout'] and 'PATH_INTERVAL_CAP_REFUSAL' in t['stdout']
    assert 'PATH_ROUNDOFF_REFUSAL' in t['stdout'] and 'PATH_QUERY_BUDGET_REFUSALS_PASS' in t['stdout']
    # A finite material interval can dry and then be recruited again. Retained
    # cohorts keep their old birth maps; the later crossing has a new frame/time.
    # Pair the source-derived closure/reopening with a second explicit closure.
    cyclic=[]
    for domain in (1,2):
        prefix=f'original_source_domain{domain}_';rise=next(v for v in out if v['label']==prefix+'closure_contact')
        fall=next(v for v in out if v['label']==prefix+'reopening_contact')
        recruited=[v for v in rise['intervals'] if v['direction']>0]
        retired=[v for v in fall['intervals'] if v['direction']<0]
        assert recruited and retired
        node=recruited[0]['node'];birth=next(v for v in rise['crossings'] if v['node']==node)
        death=next(v for v in fall['crossings'] if v['node']==node)
        assert birth['height']==death['height']
        t1=F(birth['day']);t2=F(death['day'])+1;t3=F(birth['day'])+2
        assert t1<t2<t3
        cyclic.append(dict(domain=domain,node=node,material_height=birth['height'],first_birth_day=str(t1),
            first_death_day=str(t2),second_birth_day=str(t3),same_coordinate_new_event=True))
    return dict(cases=out,composed_prescribed_cycle=cyclic)

def run():
    profiles={opt:assess(load(RAW/(opt+'-result.json'))) for opt in ('O0','O2')}
    assert profiles['O0']==profiles['O2']
    result=dict(status='EXACT_RATIONAL_POOLED_CONTACT_PATHS_AND_SOURCE_DERIVED_DRY_REWET_CROSSINGS_PASS_O0_O2',profiles=profiles,
        source='src/process/macropore/mod_macropore_pooled_contact_path.f90',source_sha256=sha(Path(__file__).parents[2]/'src/process/macropore/mod_macropore_pooled_contact_path.f90'),
        scope='Explicit scratch primitive for one declared affine segment of already-supported actual capacities and exact endpoint cell stocks. Geometry support remains the existing nonlocal domain law. Repeated source-derived segments give prescribed contact cycles; no absorption history owner or coupled cycle is implemented by this record.',
        arithmetic='Exact Fraction oracle at binary64 inputs; conditional real128 arithmetic/print comparison2e-32. No claim that arbitrary dynamic shrinkage/support trajectories are affine. Constant-topology positive cells and always-absent cells only.',
        native_codec_added=False,current198_runtime_integration=False,production_default_changed=False,model_period_invocations=0,
        original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print([(c['label'],c['native_profile_work']) for c in profiles['O0']['cases']])

if __name__=='__main__':run()
