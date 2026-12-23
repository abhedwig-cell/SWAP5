"""One first affected active-root application; preserve it for subsequent independent qualification."""
import argparse,json,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from app.soil_energy08 import original_project as public
from app.soil_energy08.protocol import frames
from tests.nomacro_energy08.audit import audit
CODE='34580a55db3305e30b538bb22d8f7153e4729fde'
def run(bundle,case,forcing,out):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir())
 for path in ['app','src','reference']:assert git('rev-parse',actor+':'+path)==git('rev-parse',CODE+':'+path)
 selected=public.preflight(case,forcing);assert selected['SWCROP']==1 and selected['SWMACRO']==selected['SWTILL']==selected['SWDRA']==0 and selected['SWBOTB']==6
 binding=public.identity(bundle,case,forcing);build=json.loads((bundle/'BUILD.json').read_bytes());assert binding['build']['water_acceptance']['policy']=='energy-cell-stock-v1'
 r=dict(status='BEFORE_ROOT103_FIRST_AFFECTED_APPLICATION',actual_execution_source=actor,actual_compile_source=build['actual_source'],unchanged_app_src_reference_authority=CODE,binding=binding,actual_model_child_processes=0,logical_public_model_calls=0,compiler_executions=0,child_processes=[],whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(out/'FIRST103.json').write_text(json.dumps(r,indent=2)+'\n')
 old=subprocess.Popen
 def observed(*args,**kwargs):
  cmd=args[0] if args else kwargs['args'];cmd=list(map(str,cmd)) if not isinstance(cmd,str) else [cmd];name=pathlib.Path(cmd[0]).stem.lower();row=dict(argv=cmd,status='BEFORE_CHILD');r['child_processes'].append(row);save()
  try:p=old(*args,**kwargs)
  except Exception as e:row.update(status='LAUNCH_FAILURE_NO_PROCESS',exception=type(e).__name__);save();raise
  if name in ['energy08-donor','day_kernel']:r['actual_model_child_processes']+=1
  if name in ['gcc','gfortran','ar']:r['compiler_executions']+=1
  row.update(status='STARTED',pid=p.pid);save();return p
 save();subprocess.Popen=observed
 try:
  r['logical_public_model_calls']=1;save();r['public_run']=public.run(bundle,case,forcing,out/'full',2);save()
  trace=out/'full/original/energy08-trace.txt';rows=list(frames(trace));assert rows and all(v[3]['produced'] for v in rows)
  r['observed_accepted_frames']=len(rows);r['actual_water_out_cm']=sum(sum(c['water_out']) for _,_,c,_ in rows);r['actual_water_in_cm']=sum(sum(c['water_in']) for _,_,c,_ in rows);r['positive_actual_root_export_observed']=r['actual_water_out_cm']>0;r['independent_sensible_energy']=audit(trace)
  r.update(status='ROOT103_FIRST_AFFECTED_APPLICATION_COMPLETE_INDEPENDENT_ROOT_BOOKS_AND_COLD_PENDING',root_interface_qualified=False,cold_qualified=False,internal_rollback_reused_from_unchanged102_not_reexecuted=True);save()
 except BaseException as e:r.update(status='ROOT103_ORIGINAL_FIRST_APPLICATION_REFUSAL_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=old
 assert r['compiler_executions']==0 and git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');print(json.dumps({k:r[k] for k in ['status','logical_public_model_calls','actual_model_child_processes','observed_accepted_frames','actual_water_out_cm','positive_actual_root_export_observed']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve())
