"""Actual new partial-drain original-water execution, with genuine cold custody."""
import argparse,contextlib,hashlib,json,os,pathlib,re,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy51.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def binding_for(bundle,case,forcing):
    c=json.loads((ROOT/'tests/nomacro_energy51/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes());cfg=forcing.read_text().splitlines();assert len(cfg)==8 and cfg[0]=='ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1'
    assert cfg[1]=='0'and list(map(float,cfg[2].split()))==[0,15,15,15,15,15]and list(map(float,cfg[3].split()))==[15,15]and cfg[4]=='2'
    assert list(map(float,cfg[5].split()))==[c[k]for k in ['shortwave_J_m2_day','longwave_J_m2_day','albedo','emissivity','sigma','air_contact_J_m2_K_day','soil_contact_J_cm2_K_day','air_temperature_C']]
    assert list(map(float,cfg[7].split()))==[2000,140,0,2100,.015625]
    text=(case/'swap.swp').read_text(encoding='cp1252');selected=inputs.switches(text);assert selected.get('SWTILL',0)==selected.get('SWMACRO',0)==0 and selected.get('SWBOTB')==6
    assert re.search(r'(?m)^\s*SNOWINCO\s*=\s*200\.0\s',text)and re.search(r'(?m)^\s*TSTART\s*=\s*2002-05-10',text)and re.search(r'(?m)^\s*TEND\s*=\s*2002-05-12',text)
    met=(case/'283.met').read_text(encoding='cp1252');assert 'Solar radiation (kJ m-2)'in met;rows=[s.split(',')for s in met.splitlines()];rows=[r for r in rows if len(r)==12 and r[3]=='2002'and r[2]=='05'and r[1]in['10','11']]
    assert len(rows)==2 and{r[1]for r in rows}=={'10','11'}and all(float(r[4])*1000==18000000 and float(r[5])==float(r[6])==15 and float(r[9])==float(r[11])==0 and float(r[10])==.25 for r in rows)
    bm=json.loads((bundle/'BUILD.json').read_bytes());actual=dict(inputs.inventory(case));assert actual==bm['input_inventory']==dict(inputs.inventory(bundle/'producer-case'))
    for path,sha in bm['sources'].items():
        b=git('cat-file','blob',bm['actual_source']+':'+path);assert sha in[H(b),H(b.replace(b'\n',b'\r\n'))]
        if path.endswith('.f90'):assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==b
    for path,sha in bm['runtime_sources'].items():assert H((ROOT/path).read_bytes())==sha
    for path,sha in bm['generated'].items():assert H((bundle/path).read_bytes())==sha
    for path,sha in bm['objects'].items():assert H((bundle/path).read_bytes())==sha
    assert H(host.executable(bundle,'energy51-donor').read_bytes())==bm['donor_sha256']and H(host.executable(bundle,'day_kernel').read_bytes())==bm['kernel_sha256'];host.validate_restart_publisher(bundle,bm['restart_publisher'])
    return dict(case=inputs.load(case,original_output=True).case,inputs=actual,compiled_producer_inputs=bm['input_inventory'],energy_model='actual-original-water-partial-liquid-drain-primary-phase-mass-energy51-v1',forcing_sha256=H(forcing.read_bytes()),execution_controller_sha256=H(pathlib.Path(__file__).read_bytes()),build=dict(actual_source=bm['actual_source'],original_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),donor_sha256=bm['donor_sha256'],kernel_sha256=bm['kernel_sha256'],restart_publisher=bm['restart_publisher']))
def run(bundle,case,forcing,output,days,restart=None,restart_day=0,probe_step=0,probe_pending_day=0):
    scope=check();assert 0<=restart_day<days<=2;output.mkdir(exist_ok=False);identity=binding_for(bundle,case,forcing);(output/'BINDING.json').write_text(json.dumps(identity,indent=2)+chr(10));origin=receipt=None
    if restart:origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,identity,origin)
    env=dict(SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),SWAP5_ENERGY51_CONFIG=str(forcing),SWAP5_ENERGY51_BINDING=H(json.dumps(identity,sort_keys=True,separators=(',',':')).encode()),SWAP5_ENERGY51_PROBE_STEP=str(probe_step)if probe_step else'',SWAP5_ENERGY51_PROBE_PENDING_DAY=str(probe_pending_day)if probe_pending_day else'');previous={k:os.environ.get(k)for k in env};os.environ.update(env);rows=[];start=time.monotonic()
    try:
        with contextlib.ExitStack()as stack:
            project=inputs.load(case,original_output=True);runner=host.DailyHost(stack,host.executable(bundle,'energy51-donor'),host.executable(bundle,'day_kernel'),case,output,[host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=identity,project=project)
            with(output/'daily.jsonl').open('w',encoding='utf8')as journal:
                for day in range(restart_day+1,days+1):
                    row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+chr(10));journal.flush();rows.append(row);assert row['committed'];assert time.monotonic()-start<600
            runner.close()
    except Exception as error:
        result=dict(status='ACTUAL_E51_ORIGINAL_WATER_FAILURE_NO_QUALIFICATION',error_type=type(error).__name__,error=str(error),accepted_days=len(rows),start_day=restart_day,end_day=days,actual_runtime_source=scope['actual_source'],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+chr(10));raise
    finally:
        for k,v in previous.items():
            if v is None:os.environ.pop(k,None)
            else:os.environ[k]=v
    result=dict(status='ACTUAL_E51_ORIGINAL_WATER_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',accepted_days=len(rows),start_day=restart_day,end_day=days,actual_runtime_source=scope['actual_source'],binding_sha256=env['SWAP5_ENERGY51_BINDING'],wall_seconds=time.monotonic()-start,probe_step=probe_step,probe_pending_day=probe_pending_day,old_original_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+chr(10));print(result);return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ['bundle','case','forcing','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
    p.add_argument('--days',type=int,required=True);p.add_argument('--restart',type=pathlib.Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--probe-step',type=int,default=0);p.add_argument('--probe-pending-day',type=int,default=0);a=p.parse_args();run(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve(),a.days,a.restart,a.restart_day,a.probe_step,a.probe_pending_day)
