"""Independent physical limits and exact-source topology controls; no Andelst run."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import os
import re
from pathlib import Path
import subprocess
import time
import zipfile
from fractions import Fraction

REPO=Path(__file__).resolve().parents[2]
RECORD=REPO/'integration/macro-complete01'
SOURCES=Path(__file__).parent
COMPILER=Path('C:/msys64/ucrt64/bin/gfortran.exe')
WORK=Path(json.loads((RECORD/'RESOURCE_PATHS.json').read_text())['O0']['path']).parent
OUTPUT=WORK/'science03-independent-benchmarks'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def command(args,cwd,timeout=20):
    start=time.monotonic()
    result=subprocess.run([str(x) for x in args],cwd=cwd,capture_output=True,text=True,timeout=timeout,
                          env=dict(os.environ,PATH=str(COMPILER.parent)+os.pathsep+os.environ.get('PATH',''),PYTHONDONTWRITEBYTECODE='1'))
    return {'argv':[str(x) for x in args],'returncode':result.returncode,'seconds':time.monotonic()-start,'stdout':result.stdout,'stderr':result.stderr}

def build_and_run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    build=Path(resources[opt]['path'])/'worker-science03-original-component-r1'
    build.mkdir(exist_ok=False)
    archive_path=REPO/'reference/swap-4.3.1/source-archives/SWAP.ZIP'
    with zipfile.ZipFile(archive_path) as archive:
        calc=archive.read('SWAP/calcgwl.f90')
        rate=archive.read('SWAP/macrorate.f90').decode('utf-8-sig').replace('\r\n','\n')
    (build/'calcgwl.f90').write_bytes(calc)
    begin=rate.lower().index('      real(8) function volundr(')
    end=rate.lower().index('      end function volundr',begin)+len('      end function VolUndr')
    (build/'volundr.f90').write_text(rate[begin:end]+'\n',encoding='utf-8')
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    executable=build/'science03.exe'
    compile_result=command([COMPILER,*flags,SOURCES/'science03_fixture.f90',build/'calcgwl.f90',build/'volundr.f90',SOURCES/'science03_probe.f90','-o',executable],build)
    (build/'COMPILE.json').write_text(json.dumps(compile_result,indent=2))
    assert compile_result['returncode']==0,compile_result['stderr']
    run=command([executable],build)
    (build/'RUN.json').write_text(json.dumps(run,indent=2))
    assert run['returncode']==0,run
    rows=[]
    for line in run['stdout'].splitlines():
        tokens=line.split();rows.append({'kind':tokens[0],'values':[float(x) for x in tokens[1:]]})
    return {'optimization':opt,'flags':flags,'executable_sha256':sha(executable),'source_sha256':{str(p):sha(p) for p in [SOURCES/'science03_fixture.f90',build/'calcgwl.f90',build/'volundr.f90',SOURCES/'science03_probe.f90']},'seconds':run['seconds'],'rows':rows}

def build_satflow(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    build=Path(resources[opt]['path'])/'worker-science03-satflow-component'
    build.mkdir(exist_ok=False)
    with zipfile.ZipFile(REPO/'reference/swap-4.3.1/source-archives/SWAP.ZIP') as archive:
        rate=archive.read('SWAP/macrorate.f90').decode('utf-8-sig').replace('\r\n','\n')
    begin=re.search(r'^      subroutine SATFLOW\(',rate,re.M).start()
    end=re.search(r'^      subroutine ABSORPTION\(',rate,re.M).start()
    source=build/'satflow.f90';source.write_text(rate[begin:end],encoding='utf-8')
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    executable=build/'satflow.exe'
    result=command([COMPILER,*flags,SOURCES/'science03_satflow_fixture.f90',source,SOURCES/'science03_satflow_probe.f90','-o',executable],build)
    (build/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],build);(build/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        t=line.split();rows.append({'kind':t[0],'values':[float(x) for x in t[1:]]})
    return {'optimization':opt,'seconds':result['seconds'],'executable_sha256':sha(executable),'source_sha256':{str(p):sha(p) for p in [SOURCES/'science03_satflow_fixture.f90',source,SOURCES/'science03_satflow_probe.f90']},'rows':rows,'scope':'Unmodified archived SATFLOW body, fixture parameters obey CDarcy=8*P*shape*Ks*dz/dpol^2. No ABSORPTION or full model call.'}

def assess(results):
    report={'scope':'Independent benchmarks and original component controls. No production physics change, no Andelst day66 acceptance, no full-system root exclusion.','components':results}
    # Analytic two-reservoir solution, independently compared with implicit Euler.
    reference=.08+.08*.6*(1-math.exp(-2.5))
    reservoir=[]
    for record in results:
        rows=[r['values'] for r in record['rows'] if r['kind']=='RES']
        errors=[abs(r[1]-reference) for r in rows]
        assert all(r[1]>0 and r[2]>0 and abs(r[3])<1e-14 for r in rows)
        assert all(a>b for a,b in zip(errors,errors[1:]))
        assert 1.8<errors[-2]/errors[-1]<2.1
        reservoir.append({'opt':record['optimization'],'exact_matrix_storage':reference,'errors':errors,'last_error_ratio':errors[-2]/errors[-1]})
    report['one_cell_two_storage_time_convergence']=reservoir
    topology=[];wall=[]
    for record in results:
        groups={}
        for row in record['rows']:
            v=row['values']
            if row['kind']=='GWL':groups.setdefault((int(v[0]),v[1]),{})[int(v[2])]=v[3:]
        for (n,eps),sides in groups.items():
            jump=sides[1][1]-sides[-1][1]
            if eps<=1e-8:assert .09999<jump<.10001
            topology.append({'opt':record['optimization'],'n':n,'epsilon':eps,'gwl_minus':sides[-1][0],'gwl_plus':sides[1][0],'storage_floor_jump_cm':jump,'air_deficit_cm':sides[-1][2]})
        pairs={}
        for row in record['rows']:
            if row['kind']=='WALL':
                v=row['values'];pairs.setdefault(int(v[0]),{})[int(v[1])]=v[2:]
        for n,sides in pairs.items():
            mask_jump=sides[1][0]-sides[-1][0];continuous_jump=sides[1][1]-sides[-1][1]
            assert abs(continuous_jump)<1e-8
            assert abs(mask_jump*n-.6)<2e-6
            assert all(abs(q[1]-.495)<1e-8 for q in sides.values())
            wall.append({'opt':record['optimization'],'n':n,'whole_cell_mask_jump_cm_per_day':mask_jump,'geometric_overlap_jump':continuous_jump,'overlap_fluxes':[sides[-1][1],sides[1][1]],'analytic_flux_at_boundary':.495})
    report['pristine_source_groundwater_topology']=topology
    report['partial_and_full_wall_grid_convergence']=wall
    # Separate exact interval certificate for a constructed scalar model only.
    dt=Fraction(1,10);a=Fraction(1,20)
    minus_root=a;plus_root=a-dt
    assert minus_root>=0 and plus_root<0
    report['scalar_branch_certificate']={'operator':'F=x-1/20+(1/10)*1[x>=0]','minus_branch_root':str(minus_root),'minus_root_admissible':False,'plus_branch_root':str(plus_root),'plus_root_admissible':False,'F_at_zero':'1/20','verdict':'ROOT_NONEXISTENCE_PROVEN_FOR_THIS_SCALAR_MANUFACTURED_MODEL_ONLY','full_day66_verdict':'UNKNOWN','proof':'Both affine half-lines have exactly one algebraic root, each outside its own half-line; x=0 has nonzero residual. This exhausts the real line.','graph_root':{'x':0,'gamma':'1/2'},'graph_physical_interpretation':'Not established by the algebraic certificate.'}
    # Exact rational exclusion for a reduced, manufactured source-derived budget
    # composition. This excludes every epsilon in [-.01,.01], NOT all 112 heads.
    budget_certificates=[]
    demand=Fraction(1,2000)  # .05 cm/day for .01 day
    for n in (9,17,33,65,129):
        width=Fraction(10,n)
        deficit=Fraction(0)
        for i in range(1,n+1):
            z=-Fraction(2*i-1,2)*width
            old_h=(z+5)**2/25-Fraction(1,100)
            deficit+=Fraction(1,100)*max(-old_h,0)*width
        assert 0<deficit<demand<Fraction(1,10)
        budget_certificates.append({'n':n,'initial_air_deficit_exact_cm':str(deficit),'initial_air_deficit_cm':float(deficit),'negative_branch_residual_upper_bound_cm':float(deficit-demand),'nonnegative_branch_residual_exact_cm':str(deficit),'nonexistence_scope':'One-dimensional prescribed pressure-shape family epsilon in [-.01,.01], with constant nonnegative potential transfer and the source-derived IC storage floor. Not the complete Richards operator.','proof':'For epsilon<0, the central negative node separates the main groundwater level below z=-5, hence volume floor<=.1 and available macro water>=.1 exceeds .0005 demand. F=M(epsilon)-M_old-demand<=deficit-demand<0. For epsilon>=0, GWL=0, floor=W_old=.2 and transfer=0, giving F=deficit>0. This partitions the whole specified epsilon domain.','physical_budget_solution_if_floor_not_imposed':{'common_transfer_cm':float(deficit),'macro_new_cm':float(Fraction(1,5)-deficit),'matrix_new_cm':4.5},'meaning':'A conservative stock pair exists, but this reduced original discrete composition cannot represent it with its specified pressure-shape family and endpoint flux rule.'})
    report['source_derived_reduced_budget_certificate']=budget_certificates
    # Drying/wetting fronts: analytic integral of prescribed contact area.
    fronts=[]
    for direction in ('DRY_TO_WET','WET_TO_DRY'):
        errors=[]
        for n in (4,8,16,32,64,128):
            dt=1/n
            amount=sum(.02*10*((k*dt) if direction=='DRY_TO_WET' else (1-k*dt))*dt for k in range(1,n+1))
            errors.append(abs(amount-.1))
        assert all(abs(a/b-2)<1e-10 for a,b in zip(errors,errors[1:]))
        fronts.append({'direction':direction,'reference_amount_cm':.1,'errors':errors,'scope':'Prescribed moving front quadrature; boundary supply required to impose that front is separate, not a closed unforced SWAP prediction.'})
    report['moving_contact_time_convergence']=fronts
    # Common transfer, with internal inflow entered with opposite sign in matrix.
    stocks=[]
    for label,stored,inflow,demand,capacity,internal in [('STOCK_LIMITED',.01,0,.1,.2,False),('INTERNAL_INFLOW',.01,.03,.1,.2,True),('CAPACITY_LIMITED',.19,0,-.1,.2,True),('DRY_TO_WET',0,0,-.02,.2,True)]:
        transfer=max(stored+inflow-capacity,min(stored+inflow,demand))
        mp_new=stored+inflow-transfer
        matrix_new=.3+transfer-(inflow if internal else 0)
        expected=.3+stored+(0 if internal else inflow)
        assert 0<=mp_new<=capacity+1e-15 and matrix_new>=0
        assert abs(mp_new+matrix_new-expected)<1e-15
        stocks.append({'case':label,'macro_old':stored,'internal_inflow':inflow if internal else 0,'external_inflow':0 if internal else inflow,'desired_transfer':demand,'accepted_transfer':transfer,'macro_new':mp_new,'matrix_new':matrix_new,'water_balance_error':mp_new+matrix_new-expected})
    report['conservative_bounded_transfer']=stocks
    mean_sqrt=.5*math.sqrt(1)+.5*math.sqrt(9);sqrt_mean=math.sqrt(.5*1+.5*9)
    assert abs(mean_sqrt-sqrt_mean)>.2
    history_errors=[]
    for n in (8,16,32,64,128,256):
        absorption=sum(math.sqrt(1-(i+.5)/n)/n for i in range(n))
        history_errors.append(abs(absorption-2/3))
    assert all(a>b for a,b in zip(history_errors,history_errors[1:]))
    report['contact_history']={'two_equal_wall_patch_ages':[1,9],'area_weighted_sqrt_age':mean_sqrt,'sqrt_of_area_weighted_age':sqrt_mean,'lumped_clock_averaging_exact':False,'moving_wetting_front_analytic_absorption':2/3,'midpoint_grid_errors':history_errors,'scope':'Constant sorptivity manufactured reference. This does not establish a replacement for original variable-sorptivity event/reference laws.'}
    histories=[]
    for pattern in ((True,False),(False,True)):
        age=0.0
        for wet in pattern:
            age=age+.5 if wet else 0.0
        histories.append({'wet_dry_order':list(pattern),'wet_time_fraction':.5,'final_event_age':age,'theoretical_current_event_sorption':math.sqrt(age)})
    assert histories[0]['final_event_age']!=histories[1]['final_event_age']
    report['graph_occupation_history_underdetermination']={'examples':histories,'finding':'Identical phase fraction does not identify final event age or current-event theoretical reference. Gamma alone does not specify a temporal mixing history. Spatial mixing likewise cannot be recovered from a mean age because sqrt is nonlinear. This does not exclude a separately derived deterministic complementarity law; it excludes inferring one by averaging branch clocks.'}
    a,b=results
    max_difference=max(abs(x-y) for ra,rb in zip(a['rows'],b['rows']) for x,y in zip(ra['values'],rb['values']))
    assert len(a['rows'])==len(b['rows']) and max_difference<1e-12
    report['O0_O2_max_numeric_difference']=max_difference
    report['decision']='ROUTE_C_FOR_PRODUCTION; GEOMETRIC_CONTACT_AND_CONSERVATIVE_STORAGE_REMAIN_EXPERIMENTAL_SUBSYSTEM_CANDIDATES'
    satflow=[json.loads((OUTPUT/('satflow-'+v+'.json')).read_text()) for v in ('O0','O2')]
    for component in satflow:
        for row in component['rows']:
            v=row['values']
            if row['kind']=='FACE':
                eps,side,incoming,outgoing=v
                assert incoming==0
                assert abs(outgoing-(0 if side<0 else .04*(3-eps)*.01))<1e-14
            elif row['kind']=='PARTIAL_OUT':assert abs(v[1]-.001)<1e-14 and v[0]==0
            elif row['kind']=='PARTIAL_IN':assert abs(v[0]-.000075)<1e-14 and v[1]==0
            elif row['kind']=='SEEPAGE':assert abs(v[0]-.0003)<1e-14 and v[1]==0
    assert satflow[0]['rows']==satflow[1]['rows']
    report['original_satflow_component']=satflow
    report['retained_initial_control']='Original component r0 GWL/reservoir rows remain valid. Its manufactured wall comparator applied the matrix wet fraction to OUTGOING SATFLOW; direct source review showed only incoming SATFLOW does that. R1 corrects this comparator and the expected jump coefficient from .3/n to .6/n. Both initial raw routes and Git33191cf2bb source are retained; r0 is not a native SATFLOW equivalence proof.'
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['O0','O2','satflow-O0','satflow-O2','assess']);args=parser.parse_args()
    if args.action in ('O0','O2'):
        previous=OUTPUT/('component-'+args.action+'.json')
        if previous.exists():
            initial=OUTPUT/('component-'+args.action+'-initial-partial-weight-pilot.json')
            assert not initial.exists();initial.write_bytes(previous.read_bytes())
        result=build_and_run(args.action);previous.write_text(json.dumps(result,indent=2));print(json.dumps({'opt':args.action,'seconds':result['seconds'],'rows':len(result['rows'])}))
    elif args.action.startswith('satflow-'):
        opt=args.action.split('-')[1];result=build_satflow(opt);(OUTPUT/('satflow-'+opt+'.json')).write_text(json.dumps(result,indent=2));print(json.dumps({'opt':opt,'satflow_seconds':result['seconds'],'rows':len(result['rows'])}))
    else:
        result=assess([json.loads((OUTPUT/('component-'+v+'.json')).read_text()) for v in ('O0','O2')]);(RECORD/'SCIENCE03_BENCHMARKS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'decision':result['decision'],'O0_O2_max_difference':result['O0_O2_max_numeric_difference'],'topology_rows':len(result['pristine_source_groundwater_topology'])}))
