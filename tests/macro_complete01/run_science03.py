"""Independent physical limits and exact-source topology controls; no Andelst run."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import os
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
    build=Path(resources[opt]['path'])/'worker-science03-original-component'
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
            assert abs(mask_jump*n-.3)<2e-6
            assert all(abs(q[1]-.495)<1e-8 for q in sides.values())
            wall.append({'opt':record['optimization'],'n':n,'whole_cell_mask_jump_cm_per_day':mask_jump,'geometric_overlap_jump':continuous_jump,'overlap_fluxes':[sides[-1][1],sides[1][1]],'analytic_flux_at_boundary':.495})
    report['pristine_source_groundwater_topology']=topology
    report['partial_and_full_wall_grid_convergence']=wall
    # Separate exact interval certificate for a constructed scalar model only.
    dt=Fraction(1,10);a=Fraction(1,20)
    minus_root=a;plus_root=a-dt
    assert minus_root>=0 and plus_root<0
    report['scalar_branch_certificate']={'operator':'F=x-1/20+(1/10)*1[x>=0]','minus_branch_root':str(minus_root),'minus_root_admissible':False,'plus_branch_root':str(plus_root),'plus_root_admissible':False,'F_at_zero':'1/20','verdict':'ROOT_NONEXISTENCE_PROVEN_FOR_THIS_SCALAR_MANUFACTURED_MODEL_ONLY','full_day66_verdict':'UNKNOWN','proof':'Both affine half-lines have exactly one algebraic root, each outside its own half-line; x=0 has nonzero residual. This exhausts the real line.','graph_root':{'x':0,'gamma':'1/2'},'graph_physical_interpretation':'Not established by the algebraic certificate.'}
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
    a,b=results
    max_difference=max(abs(x-y) for ra,rb in zip(a['rows'],b['rows']) for x,y in zip(ra['values'],rb['values']))
    assert len(a['rows'])==len(b['rows']) and max_difference<1e-12
    report['O0_O2_max_numeric_difference']=max_difference
    report['decision']='ROUTE_C_FOR_PRODUCTION; GEOMETRIC_CONTACT_AND_CONSERVATIVE_STORAGE_REMAIN_EXPERIMENTAL_SUBSYSTEM_CANDIDATES'
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['O0','O2','assess']);args=parser.parse_args()
    if args.action in ('O0','O2'):
        result=build_and_run(args.action);(OUTPUT/('component-'+args.action+'.json')).write_text(json.dumps(result,indent=2));print(json.dumps({'opt':args.action,'seconds':result['seconds'],'rows':len(result['rows'])}))
    else:
        result=assess([json.loads((OUTPUT/('component-'+v+'.json')).read_text()) for v in ('O0','O2')]);(RECORD/'SCIENCE03_BENCHMARKS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'decision':result['decision'],'O0_O2_max_difference':result['O0_O2_max_numeric_difference'],'topology_rows':len(result['pristine_source_groundwater_topology'])}))
