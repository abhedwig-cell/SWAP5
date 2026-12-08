"""Actual bounded Snow/soil application; no historical-model-period replay."""
import argparse,contextlib,hashlib,json,os,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest()
def binding_for(bundle,case,forcing):
    meta=json.loads((bundle/'BUILD.json').read_bytes())
    assert dict(inputs.inventory(case))==meta['input_inventory']
    for path,pin in {**meta['sources'],**meta['runtime_sources']}.items():assert H((ROOT/path).read_bytes())==pin,path
    for name,pin in meta['generated'].items():assert H((bundle/name).read_bytes())==pin,name
    assert H(host.executable(bundle,'energy28-donor').read_bytes())==meta['donor_sha256']
    assert H(host.executable(bundle,'day_kernel').read_bytes())==meta['kernel_sha256']
    host.validate_restart_publisher(bundle,meta['restart_publisher'])
    identity=dict(case=inputs.load(case,original_output=True).case,inputs=meta['input_inventory'],
      build=dict(restart_publisher=meta['restart_publisher'],actual_build_receipt_sha256=H((bundle/'BUILD.json').read_bytes()),
        donor_sha256=meta['donor_sha256'],kernel_sha256=meta['kernel_sha256']),
      energy_model='original-daily-isothermal-snow-warm-soil-energy28-v1',forcing_sha256=H(forcing.read_bytes()))
    return identity
def run(bundle,case,forcing,output,days,restart=None,restart_day=0,*,probe_late_day=0,probe_pending_day=0):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    identity=binding_for(bundle,case,forcing)
    output.mkdir(exist_ok=False)
    (output/'BINDING.json').write_text(json.dumps(identity,indent=2)+'\n')
    origin=receipt=None
    if restart:
        origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,identity,origin)
    env=dict(SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),
      SWAP5_ENERGY28_CONFIG=str(forcing),SWAP5_ENERGY28_BINDING=H(json.dumps(identity,sort_keys=True,separators=(',',':')).encode()),
      SWAP5_ENERGY28_PROBE_LATE_DAY=str(probe_late_day) if probe_late_day else '',
      SWAP5_ENERGY28_PROBE_PENDING_DAY=str(probe_pending_day) if probe_pending_day else '')
    previous={k:os.environ.get(k) for k in env};os.environ.update(env)
    rows=[];start=time.monotonic()
    try:
        with contextlib.ExitStack() as stack:
            project=inputs.load(case,original_output=True)
            runner=host.DailyHost(stack,host.executable(bundle,'energy28-donor'),host.executable(bundle,'day_kernel'),case,output,
              [host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=identity,project=project)
            with (output/'daily.jsonl').open('w',encoding='utf8') as journal:
                for day in range(restart_day+1,days+1):
                    row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush()
                    rows.append(row);assert row['committed'];assert time.monotonic()-start<180
            runner.close()
    except Exception as error:
        result=dict(status='ACTUAL_APPLICATION_FAILURE_NO_QUALIFICATION',error_type=type(error).__name__,error=str(error),accepted_days=len(rows),start_day=restart_day,end_day=days,
          actual_runtime_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),diagnostic_late_day=probe_late_day,whole_SWAP_energy_qualified=False)
        (output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+'\n');raise
    finally:
        for key,value in previous.items():
            if value is None:os.environ.pop(key,None)
            else:os.environ[key]=value
    result=dict(status='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',accepted_days=len(rows),start_day=restart_day,end_day=days,
      actual_runtime_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),binding_sha256=env['SWAP5_ENERGY28_BINDING'],wall_seconds=time.monotonic()-start,
      old_model_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--days',type=int,required=True);p.add_argument('--restart',type=pathlib.Path);p.add_argument('--restart-day',type=int,default=0)
    a=p.parse_args();run(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve(),a.days,a.restart.resolve() if a.restart else None,a.restart_day)
