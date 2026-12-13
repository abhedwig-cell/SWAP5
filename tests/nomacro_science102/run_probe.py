"""One actual public two-day callback probe per host/opt; no repeated outer campaign."""
import argparse,json,pathlib,struct,subprocess,sys,traceback
from fractions import Fraction as F
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from app.soil_energy08 import original_project as public
from app.soil_energy08.protocol import frames
from tests.nomacro_science102.application import physical,native

def read(out,standard,case):
 p=out/'full/original';count,water,heat,words=map(int,(p/'PUBLIC102_COUNTS.txt').read_text().splitlines()[1].split());assert count>10 and water==heat==1
 before=(p/'PUBLIC102_BEFORE.bin').read_bytes();assert len(before)==8*words and struct.unpack_from('<q',before,len(before)-8)[0]==4
 for n in ['PUBLIC102_AFTER_WATER.bin','PUBLIC102_AFTER_HEAT.bin']:assert (p/n).read_bytes()==before,'Public callback physical beforeimage changed after refusal'
 assert (p/'PUBLIC102_VALID_UNPUBLISHED.bin').read_bytes()==(p/'PUBLIC102_DIRECT_RETRY.bin').read_bytes(),'Complete private candidate differs after dirty-state direct retry'
 assert (p/'PUBLIC102_VALID_UNPUBLISHED.txt').read_bytes()==(p/'PUBLIC102_DIRECT_RETRY.txt').read_bytes(),'Actual full request/result or forcing clock differs after retry'
 positive=list(frames(p/'PUBLIC102_VALID_UNPUBLISHED.txt'));assert len(positive)==1 and positive[0][3]['produced']
 for name,status in [('PUBLIC102_BAD_WATER.txt',2),('PUBLIC102_BAD_HEAT.txt',5)]:
  rows=list(frames(p/name));assert len(rows)==1;_,_,c,r=rows[0];assert r['status']==status and not r['produced']
  if status==2:
   residual=[10*(F(dz)*(F(b)-F(a))-(F(c['water_face'][i])-F(c['water_face'][i+1])+F(c['water_in'][i])-F(c['water_out'][i]))) for i,(dz,a,b) in enumerate(zip(c['dz'],c['water0'],c['water1']))]
   assert max(map(abs,residual))>F(1,10**12),'Not a genuine water failure'
  else:assert c['heat_available']==[False,True],'Missing heat fault was not real'
 accepted=list(frames(p/'energy08-trace.txt'));unmodified=list(frames(standard/'full/original/energy08-trace.txt'))
 assert len(accepted)==count and accepted==unmodified and positive[0]==unmodified[4],'Probe changed accepted application trajectory or accepted a refusal frame'
 assert native(out/'full/accepted-column-1-day-2.zip')==native(standard/'full/accepted-column-1-day-2.zip'),'Probe changed complete physical native image'
 return dict(status='REAL_PUBLIC102_CALLBACK_TWO_REFUSALS_FULL_THERMAL_ARRAY_IMAGE_AND_COMPLETE_DIRECT_RETRY_PASS',accepted_callbacks=count,real_water_refusals=water,real_missing_heat_refusals=heat,full_declared_image_words=words,accepted_callbacks_before_faults=4,unpublished_valid_and_direct_retry_complete_requests_and_results_exact=True,no_global_restore_between_refusals_and_retry=True,accepted_trace_and_complete_physical_native_exact_to_uninstrumented_public_application=True,physical=physical(p/'energy08-trace.txt',case),candidate_physical=physical(p/'PUBLIC102_VALID_UNPUBLISHED.txt',case),universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,automatic_CLI_internal_retry_claimed=False,whole_SWAP_energy_qualified=False)

def run(bundle,case,forcing,out,standard):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');r=dict(status='BEFORE_PUBLIC102_REAL_CALLBACK_PROBE',actual_execution_source=actor,probe_BUILD=json.loads((bundle/'BUILD.json').read_bytes()),logical_public_model_calls=0,actual_model_child_processes=0,compiler_executions=0,children=[],excluded_pair_actual_selections=0)
 def save():(out/'PROBE_RESULT102.json').write_text(json.dumps(r,indent=2)+'\n')
 original=subprocess.Popen
 def observed(*args,**kwargs):
  cmd=args[0] if args else kwargs['args'];cmd=list(map(str,cmd));name=pathlib.Path(cmd[0]).stem.lower();row=dict(argv=cmd,cwd=str(kwargs.get('cwd',pathlib.Path.cwd())),status='BEFORE_PROCESS');r['children'].append(row)
  if name in ['energy08-donor','day_kernel']:r['attempted_model_child_processes']=r.get('attempted_model_child_processes',0)+1
  save()
  try:p=original(*args,**kwargs)
  except Exception as e:row.update(status='LAUNCH_FAILURE_NO_PROCESS',exception=type(e).__name__);save();raise
  if name in ['energy08-donor','day_kernel']:r['actual_model_child_processes']+=1
  if name in ['gfortran','gcc','ar']:r['compiler_executions']+=1
  row.update(pid=p.pid,status='STARTED');save();return p
 save();subprocess.Popen=observed
 try:
  r['logical_public_model_calls']=1;save();public.run(bundle,case,forcing,out/'full',2)
  r['science']=read(out,standard,case);assert r['compiler_executions']==0;r['status']=r['science']['status'];save()
 except BaseException as e:r.update(status='PUBLIC102_REAL_CALLBACK_PROBE_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_PROBE_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=original
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');print(json.dumps({k:r[k] for k in ['status','logical_public_model_calls','actual_model_child_processes','compiler_executions']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--standard',type=pathlib.Path,required=True);a=p.parse_args();run(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve(),a.standard.resolve())
