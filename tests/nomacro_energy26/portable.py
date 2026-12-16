"""One current native qualification from real retained per-host physics objects."""
import argparse,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy26 import application,finish_application,later_harvest,rollback,component
from tests.nomacro_energy26.retained import recover,H
from tests.nomacro_energy25.ledger import audit

def fresh_rollback_energy(output,original):
 output.mkdir(exist_ok=False);reports=[]
 for bottom in ('bottom1','bottom2'):
  for d in sorted((original/bottom).iterdir()):
   if d.is_dir() and (d/'energy08-trace.txt').exists():
    r=audit(d,output/(bottom+'-'+d.name));reports.append(dict(bottom=bottom,role=d.name,frames=r['frames'],maximum_whole=max(float(q['observation']['maximum_absolute_residuals']['whole']) for q in r['trials'])))
 result=dict(status='CURRENT_REAL_B1_TRIALS_FRESH_COMPLETE_ENERGY_PASS',frames=sum(q['frames'] for q in reports),maximum_whole=max(q['maximum_whole'] for q in reports),reports=reports,model_periods_executed=0)
 assert result['maximum_whole']<=1e-9
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result

def run(output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);start=time.monotonic();prior,receipt=recover(output/'reused',opt)
 provider=prior/'provider/build';application.run(output/'application',prior,provider,opt)
 first=finish_application.finish(output/'application');second=later_harvest.run(output/'later-harvest',output/'application')
 state=component.run(output/'state',opt,compiled_state=output/'application/energy')
 rb=rollback.run(output/'rollback',output/'application/energy',provider);energy=fresh_rollback_energy(output/'rollback-energy',output/'rollback')
 assert state['refusal_controls']==83 and state['fresh_event_frames']==11 and rb['complete_semantic_export_owner_refusal_bytes']==204
 result=dict(status='NATIVE_COMPLETE_ENERGY_ORIGINAL_CROP_LOSS_FULL_EXPORT_OWNER_ROLLBACK_AND_COLD_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler_sha256=receipt['compiler_sha256'],original_compiled_producer=receipt['original_compiled_source'],reused=H((output/'reused/REUSED.json').read_bytes()),application=first,later_harvest=second,state=state,rollback=rb,rollback_energy=energy,new_wrappers_compiled=5,original_legacy_compiles=0,unchanged_modern_physics_compiles=0,old_qualified_project_periods_repeated=0,unique_manufactured_primary_days=9,new_cold_continuation_days=7,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,strict_all_private_B1_workspace_restored=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('application','later_harvest','state','rollback','rollback_energy')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
