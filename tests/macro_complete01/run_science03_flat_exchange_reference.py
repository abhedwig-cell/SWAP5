"""Independent full selected-period exchange/inventory assessment.

First activation uses the existing direct nonlinear real128 oracle. Subsequent
steps use a separate analytic contact enclosure with a raw-source endpoint
bound. Each accepted step assessment has its own unchanged20000work budget;
the complete fixed short period has a20second external route limit.
"""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_flat_active_history import FlatOwner
from run_science03_closed_fill_phase import setup
from run_science03_flat_time_refinement import RAW as SOURCE
from run_science03_integrated_release_reference import RAW as FIRST
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha

RAW=SOURCE.parent/'flat-exchange-reference';RAW.mkdir(exist_ok=True)


def load(p):return json.loads(p.read_text())


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-flat-exchange-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    here=Path(__file__).parent;src=here/'science03_flat_exchange_reference.f90';module=here/'science03_reference_gauss.f90';exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,module,src,'-o',exe],folder)
    value=dict(recipe=recipe,source_sha256=sha(src),module_sha256=sha(module),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:value['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(value,indent=2)+'\n');assert recipe['returncode']==0,value


def invoke(build,rows,label):
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    path=RAW/(label+'-input.txt');path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    assert sha(build['executable'])==build['executable_sha256']
    begin=time.monotonic();r=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
    raw=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin,
        executable_sha256=build['executable_sha256'],input_sha256=sha(path))
    (RAW/(label+'-native.json')).write_text(json.dumps(raw,indent=2)+'\n');assert r.returncode==0,raw
    return list(map(D,r.stdout.split()))


def assessment(opt,n,ns):
    begin=time.monotonic();parent,_=setup(opt);owner=FlatOwner(parent,None if ns==8 else gauss(ns))
    o=owner.reference;c=parent.water.coefficients
    prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
    build=load(RAW/(opt+'-build.json'));firstbuild=load(FIRST/(opt+'-reference-build.json'))
    assert build['source_sha256']==sha(Path(__file__).with_name('science03_flat_exchange_reference.f90'))
    assert firstbuild['source_sha256']==sha(Path(__file__).with_name('science03_integrated_release_reference.f90'))
    records=[];Btotal=D(0);Jlower=D(0);Jupper=D(0);maximumwork=0;sourcehashes=[]
    for step in range(1,n+1):
        path=SOURCE/(prefix+f'-step{step}.bin');state=owner.restore(path.read_bytes());sourcehashes.append(sha(path))
        old=state.parent if step==1 else previous;tau=state.time-old.time
        if step==1:
            pair=[]
            for order in (16,24):
                rows=[(tau,.405-state.theta,old.macro/.05,o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,
                    o.seed.calibration['factor'],c[40],c[41],parent.E,state.macro/.05),(ns,order,order-4),*o.nodes]
                v=invoke(firstbuild,rows,prefix+f'-step1-first-{order}');assert len(v)==11
                assert int(v[9])<=20000;maximumwork=max(maximumwork,int(v[9]));pair.append(v)
            B=pair[-1][0];lo=hi=pair[-1][4];T=pair[-1][5];work=int(pair[-1][9])
            quad=max(abs(pair[0][i]-pair[1][i]) for i in (0,1,2,3,4))
            assert quad<D('2e-20')
            diagnostics=dict(direct_first_activation=True,quadrature16_24_difference=str(quad),work=work)
        else:
            rows=[(o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],
                parent.E,.95,.05,.405,.001,-.5),(step,ns)]
            rows+=[tuple(getattr(b,k) for k in ('begin','end','theta0','theta1','left','right')) for b in state.epoch.births]
            rows+=list(o.nodes)
            v=invoke(build,rows,prefix+f'-step{step}-enclosure');assert len(v)==17
            B=v[1];lo=v[11];hi=v[12];T=v[10];work=int(v[15]);assert work<=20000
            quad=max(abs(v[2*k+1]-v[2*k]) for k in range(4));assert quad<D('2e-20')
            assert lo<=hi and v[13]>0 and v[14]>0
            maximumwork=max(maximumwork,work)
            diagnostics=dict(analytical_clock_and_contact_enclosure=True,quadrature16_24_difference=str(quad),
                work=work,old_young_excess_upper_cm=str(v[8]),new_birth_startup_omission_upper_cm=str(v[9]),
                partial_clock_monotone_margin=str(v[13]),whole_older_Darcy_margin=str(v[14]),
                maximum_young_contact_age=str(v[16]))
        actualJ=D.from_float(state.exchange)-D.from_float(old.exchange)
        matrix0=D.from_float(old.matrix);matrix1=D.from_float(state.matrix)
        macro0=D.from_float(old.macro);macro1=D.from_float(state.macro)
        Jexpected=matrix1-matrix0-B
        errors=dict(matrix=[matrix0+B+lo-matrix1,matrix0+B+hi-matrix1],
            macro=[macro0+D.from_float(.05)*D.from_float(tau)-hi-macro1,
                macro0+D.from_float(.05)*D.from_float(tau)-lo-macro1],
            exchange_ledger=[lo-actualJ,hi-actualJ])
        # Compare absolute physical inventory accuracy. Analytic contact
        # uncertainty and all actual counter reconstruction errors are exposed.
        assert max(abs(x) for a in errors.values() for x in a)<D('2e-14'),errors
        assert abs(T-D.from_float(state.epoch.reference))<D('1e-18')
        records.append(dict(step=step,boundary=str(B),exchange=[str(lo),str(hi)],
            exchange_enclosure_width=str(hi-lo),physical_inventory_errors={k:list(map(str,a)) for k,a in errors.items()},
            source_counter_difference=str(T-D.from_float(state.epoch.reference)),
            proposed_exchange_inside_analytic_enclosure=lo<=actualJ<=hi,
            exact_stock_exchange_inside_analytic_enclosure=lo<=Jexpected<=hi,**diagnostics))
        Btotal+=B;Jlower+=lo;Jupper+=hi;previous=state
    start=state.parent;elapsed=D.from_float(state.time)-D.from_float(start.time)
    matrix_res=[D.from_float(start.matrix)+Btotal+j-D.from_float(state.matrix) for j in (Jlower,Jupper)]
    macro_res=[D.from_float(start.macro)+D.from_float(.05)*elapsed-j-D.from_float(state.macro) for j in (Jupper,Jlower)]
    boundary_diff=Btotal-(D.from_float(state.boundary)-D.from_float(start.boundary))
    assert max(map(abs,matrix_res+macro_res+[boundary_diff]))<D('2e-14')
    return dict(status='INDEPENDENT_COMPLETE_SELECTED_PERIOD_EXCHANGE_AND_INVENTORY_ASSESSMENT_PASSED',
        optimization=opt,steps=n,source_order=ns,seconds=time.monotonic()-begin,records=records,
        period_boundary=str(Btotal),period_exchange=[str(Jlower),str(Jupper)],
        period_matrix_residual=list(map(str,matrix_res)),period_macro_residual=list(map(str,macro_res)),
        period_boundary_ledger_difference=str(boundary_diff),maximum_assessment_work=maximumwork,
        assessment_work_cap_per_accepted_step=20000,source_native_sha256=sourcehashes,
        source_sha256=sha(Path(__file__)),reference_source_sha256=build['source_sha256'],
        compiler_sha256=build['compiler_sha256'],reference_executable_sha256=build['executable_sha256'],
        scope='Independent real128 direct nonlinear first activation, then analytical positive-clock/young-contact enclosures and independently integrated whole Darcy/boundary. Raw material sources only; no supplied proposed clocks, fluxes, derivative envelopes or roots. Gauss16/24 agreement is observed, not a formal quadrature or IEEE proof.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)


if __name__=='__main__':
    if len(sys.argv)==4:
        opt=sys.argv[1];n,ns=map(int,sys.argv[2:])
        with localcontext() as ctx:ctx.prec=70;value=assessment(opt,n,ns)
        prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
        (RAW/(prefix+'-result.json')).write_text(json.dumps(value,indent=2)+'\n')
        print(json.dumps({k:value[k] for k in ('status','optimization','steps','source_order','seconds','period_matrix_residual','period_macro_residual','maximum_assessment_work')}))
    else:
        for opt in ('O0','O2'):build(opt)
        for n,ns in ((2,8),(4,8),(8,8),(16,8),(16,16),(16,32)):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),str(ns)],capture_output=True,text=True,timeout=20)
                prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
                (RAW/(prefix+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
