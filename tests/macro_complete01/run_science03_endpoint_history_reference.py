"""Independent original-law complete endpoint-history period inventories."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_endpoint_history import EndpointOwner
from run_science03_endpoint_history import RAW
from run_science03_endpoint_release import RAW as FIRST
from run_science03_closed_fill_phase import setup
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha


def load(p):return json.loads(p.read_text())


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-endpoint-history-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    src=Path(__file__).with_name('science03_endpoint_history_reference.f90');module=src.with_name('science03_reference_gauss.f90');exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,module,src,'-o',exe],folder)
    value=dict(recipe=recipe,source_sha256=sha(src),module_sha256=sha(module),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:value['executable_sha256']=sha(exe)
    (RAW/(opt+'-reference-build.json')).write_text(json.dumps(value,indent=2)+'\n');assert recipe['returncode']==0,value


def invoke(build,rows,label):
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    path=RAW/(label+'-input.txt');path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    assert sha(build['executable'])==build['executable_sha256']
    r=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
    raw=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,executable_sha256=build['executable_sha256'],input_sha256=sha(path))
    (RAW/(label+'-native.json')).write_text(json.dumps(raw,indent=2)+'\n');assert r.returncode==0,raw
    return list(map(D,r.stdout.split()))


def child(opt,n,ns):
    begin=time.monotonic();parent,_=setup(opt);owner=EndpointOwner(parent,None if ns==8 else gauss(ns));o=owner.reference;c=parent.water.coefficients
    prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
    build=load(RAW/(opt+'-reference-build.json'));firstbuild=load(FIRST/(opt+'-reference-build.json'))
    assert build['source_sha256']==sha(Path(__file__).with_name('science03_endpoint_history_reference.f90'))
    assert firstbuild['source_sha256']==sha(Path(__file__).with_name('science03_endpoint_release_reference.f90'))
    Bt=D(0);Jl=D(0);Jh=D(0);records=[];maxwork=0;direct_count=0
    for step in range(1,n+1):
        path=RAW/(prefix+f'-step{step}.bin');s=owner.restore(path.read_bytes());old=s.parent if step==1 else previous
        tau=s.time-old.time
        if step==1:
            pair=[]
            for order in (24,48):
                rows=[(tau,.405-s.theta,old.macro/.05,o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E,s.macro/.05),
                    (ns,order),*o.nodes]
                v=invoke(firstbuild,rows,prefix+f'-step1-reference-{order}');assert len(v)==9 and int(v[7])<=20000;pair.append(v)
            assert abs(pair[0][1]-pair[1][1])*D.from_float(tau)<D('2e-20')
            B=pair[1][0];lo=hi=pair[1][1];T=pair[1][2];work=int(pair[1][7]);extra=dict(direct_first_activation=True)
        else:
            flag=int(n==2 and ns==8)
            rows=[(o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E,.95,.05,.405,.001,-.5),
                (step,ns,flag)]
            rows+=[tuple(getattr(b,k) for k in ('begin','end','theta0','theta1','left','right')) for b in s.epoch.births];rows+=list(o.nodes)
            v=invoke(build,rows,prefix+f'-step{step}-reference');assert len(v)==13
            B,lo,hi,T=v[:4];work=int(v[11]);assert work<=20000 and lo<=hi and v[8]>0 and v[10]>0
            extra=dict(whole_older_Darcy_margin=str(v[8]),young_support_maximum_age=str(v[9]),partial_clock_monotone_margin=str(v[10]),
                nonlinear_clock_derivative_upper=str(v[7]),direct_nonlinear_rate=str(v[12]))
            if flag:
                assert lo<v[12]<hi;direct_count+=1
        maxwork=max(maxwork,work);dt=D.from_float(tau);B*=dt;lo*=dt;hi*=dt
        actualJ=D.from_float(s.exchange)-D.from_float(old.exchange)
        errors=dict(matrix=[D.from_float(old.matrix)+B+lo-D.from_float(s.matrix),D.from_float(old.matrix)+B+hi-D.from_float(s.matrix)],
            macro=[D.from_float(old.macro)+D.from_float(.05)*dt-hi-D.from_float(s.macro),D.from_float(old.macro)+D.from_float(.05)*dt-lo-D.from_float(s.macro)],
            exchange=[lo-actualJ,hi-actualJ])
        assert max(abs(x) for a in errors.values() for x in a)<D('2e-14')
        assert abs(T-D.from_float(s.epoch.reference))<D('1e-18')
        records.append(dict(step=step,boundary=str(B),exchange=[str(lo),str(hi)],errors={k:list(map(str,a)) for k,a in errors.items()},
            source_counter_difference=str(T-D.from_float(s.epoch.reference)),work=work,**extra))
        Bt+=B;Jl+=lo;Jh+=hi;previous=s
    start=s.parent;elapsed=D.from_float(s.time)-D.from_float(start.time)
    matrix=[D.from_float(start.matrix)+Bt+j-D.from_float(s.matrix) for j in (Jl,Jh)]
    macro=[D.from_float(start.macro)+D.from_float(.05)*elapsed-j-D.from_float(s.macro) for j in (Jh,Jl)]
    bdiff=Bt-(D.from_float(s.boundary)-D.from_float(start.boundary))
    assert max(map(abs,matrix+macro+[bdiff]))<D('2e-14')
    result=dict(status='INDEPENDENT_COMPLETE_ENDPOINT_HISTORY_PERIOD_EXCHANGE_AND_INVENTORY_PASSED',optimization=opt,
        steps=n,source_order=ns,seconds=time.monotonic()-begin,records=records,period_matrix_residual=list(map(str,matrix)),
        period_macro_residual=list(map(str,macro)),period_boundary_ledger_difference=str(bdiff),period_exchange=list(map(str,(Jl,Jh))),
        maximum_assessment_work=maxwork,direct_actual_nonlinear_clock_crosschecks=direct_count,
        source_sha256=sha(Path(__file__)),reference_source_sha256=build['source_sha256'],
        scope='Direct nonlinear first activation, then independent raw-source clock-derivative/young-contact bounds with exactly evaluated endpoint Darcy and boundary. Actual nonlinear common clock directly checked on the2step history. No proposed clock, flux, root or derivative bounds enter the reference.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(prefix+'-reference-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','steps','source_order','seconds','period_matrix_residual','period_macro_residual','maximum_assessment_work')}))


if __name__=='__main__':
    if len(sys.argv)==4:
        with localcontext() as ctx:ctx.prec=70;child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):build(opt)
        for n,ns in ((1,8),(2,8),(4,8),(8,8),(16,8),(16,16),(16,32)):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),str(ns)],capture_output=True,text=True,timeout=20)
                prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
                (RAW/(prefix+'-reference-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
