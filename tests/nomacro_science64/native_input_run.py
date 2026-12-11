"""Actual host execution of the pure input boundary, not a physical model run."""
import argparse,hashlib,json,platform,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science64.validate_input_boundary import validate
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def run(output):
 output.mkdir(parents=True,exist_ok=False);start=time.perf_counter();report=validate(output/'INPUT_BOUNDARY.json');elapsed=time.perf_counter()-start
 assert report['accepted_input_receipts']==12 and report['actual_input_refusals']==120
 assert report['compiler_executions']==report['model_executions']==report['old_closed_owner_executed']==report['excluded_pair_actual_selections']==0
 snapshot=output/'SOURCE_SNAPSHOT';snapshot.mkdir();paths={'.github/workflows/nomacro-science64.yml','tests/nomacro_science64/PROSPECTIVE_NATIVE_INPUT_SELECTION_V1.json'}
 for module in list(sys.modules.values()):
  name=getattr(module,'__file__',None)
  if not name:continue
  p=Path(name).resolve()
  if p.suffix=='.py' and p.is_relative_to(ROOT):paths.add(p.relative_to(ROOT).as_posix())
 inventory={}
 for name in sorted(paths):
  b=(ROOT/name).read_bytes();canonical=git('show','HEAD:'+name);assert b.replace(b'\r\n',b'\n')==canonical
  p=snapshot/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);inventory[name]=dict(bytes=len(b),sha256=H(b),actual_Git_blob_sha256=H(canonical))
 source=git('rev-parse','HEAD').decode().strip();(snapshot/'MANIFEST.json').write_text(json.dumps(dict(actual_source=source,files=inventory),indent=2))
 result=dict(status='ACTUAL_HOST_PURE_ORIGINAL_INPUT_BOUNDARY_PASS_NOT_MODEL_QUALIFICATION',actual_source=source,system=platform.system(),machine=platform.machine(),python=sys.version,python_executable_sha256=H(Path(sys.executable).read_bytes()),accepted_input_receipts=12,actual_input_refusals=120,input_validation_seconds=elapsed,original_native_input_contexts=4,original_native_input_records=12,actual_physical_model_executions=0,actual_compiler_executions=0,original_periods_reexecuted=0,old_closed_owner_executed=False,old_owner_HEAD_projected=False,active_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
