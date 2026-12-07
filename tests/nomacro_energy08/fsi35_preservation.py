"""V3 actual source reconciliation; all original FSI35 native oracles remain mandatory."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
RECORD='integration/f-ci/nomacro-complete01/CANONICAL_LEGACY_FSI35_MACRO_GATED_SOURCE_SUCCESSOR_V2.json'
RECORD_SHA='ecf157f197edab6a6b4dcddefe026c29e5efe6dd3609594a95a5af51f70a3a8f'
H=lambda b:hashlib.sha256(b).hexdigest()
def verified_successor(prior):
 def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
 raw=(ROOT/RECORD).read_bytes().replace(b'\r\n',b'\n');assert H(raw)==RECORD_SHA and raw==git('cat-file','blob','HEAD:'+RECORD)
 q=json.loads(raw);assert q['status']=='EXACT_PREEXISTING_MACRO_GATED_SOURCE_REGISTRATION_REQUIRES_UNCHANGED_FSI35_NATIVE_ORACLES'
 old=git('cat-file','blob',q['actual_first_thermal_merge']+':integration/f-ci/nomacro-complete01/'+q['historical_contract'])
 assert H(old)==q['historical_contract_sha256'] and json.loads(old)==prior
 # V3 registers the actual whole source tree. No old HEAD or tree is projected.
 current_path='integration/nomacro-energy08/FSI35_SOURCE_REGISTRATION_V3.json'
 current_raw=(ROOT/current_path).read_bytes().replace(b'\r\n',b'\n')
 assert H(current_raw)=='525d982056555815a6d4597924df8dcb7d66f15cd9b6ab4fcdbd9c9d0867aed3' and current_raw==git('cat-file','blob','HEAD:'+current_path)
 current=json.loads(current_raw)
 assert current['status']=='EXACT_CURRENT_FSI35_DEPENDENCY_CLOSURE_REQUIRES_UNCHANGED_NATIVE_ORACLES'
 assert not current['native_oracles_already_passed'] and not current['global_DATAQUAL12_waiver'] and not current['physical_source_changed_by_reconciliation']
 assert current['registration_SRC_tree']==git('rev-parse',current['registration_SRC_reference']+':src').decode().strip()
 # Unrelated separately admitted modules may grow. The actual compilation
 # inputs and actual immutable dependency resolution must remain identical.
 import io,sys
 from contextlib import redirect_stdout
 helper=prior['compile_helper'];code=git('show',helper['ref']+':'+helper['path'])
 assert H(code)==helper['sha256'];saved=sys.argv;messages=io.StringIO()
 try:
  sys.argv=[helper['path'],'--all',*prior['original_immutable_roots']]
  with redirect_stdout(messages):exec(compile(code,helper['path'],'exec'),dict(__file__=str(ROOT/helper['path']),__name__='__main__'))
 finally:sys.argv=saved
 assert [Path(value).as_posix() for value in messages.getvalue().splitlines()]==prior['actual_transitive_closure']
 for name,pin in current['FSI35_source_inventory'].items():
  assert git('rev-parse','HEAD:'+name).decode().strip()==pin==git('rev-parse',current['predecessor']+':'+name).decode().strip()
 assert len(current['FSI35_source_inventory'])==29
 assert not q['production_source_files_changed_by_this_work_unit'] and not q['global_DATAQUAL12_waiver'] and not q['native_oracles_already_passed']
 rows=q['source_inventory_overrides'];assert set(rows)=={'src/solver/mod_soil_water_solver_contract.f90','src/legacy/b1_10_port/headcalc.f90','src/adapter/mod_reference_richards_legacy_binding.f90'}
 result={}
 for path,row in rows.items():
  actual=(ROOT/path).read_bytes().replace(b'\r\n',b'\n');assert actual==git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',row['reference']+':'+path) and H(actual)==row['LF_sha256']
  assert git('rev-parse','HEAD:'+path).decode().strip()==row['git_blob']
  previous=git('cat-file','blob',prior['baseline']+':'+path);assert H(previous)==row['prior_LF_sha256']==prior['source_inventory'][path]['LF_sha256']
  assert row['prior_git_blob']==prior['source_inventory'][path]['git_blob']
  restored=actual.decode().splitlines(keepends=True)
  for edit in reversed(row['exact_inverse_line_splices']):
   start,end=edit['new_line_start'],edit['new_line_end'];assert ''.join(restored[start:end])==edit['new']
   restored[start:end]=edit['old'].splitlines(keepends=True)
  assert ''.join(restored).encode()==previous,'Changed exact preexisting source inverse: '+path
  assert row['historical_blob']==prior['registered_successors'][path]['historical_blob']
  result[path]=(row['reference'],dict(git_blob=row['git_blob'],LF_sha256=row['LF_sha256']))
 return result

def registered_successors(prior):
 rows=verified_successor(prior);result={p:dict(v) for p,v in prior['registered_successors'].items()}
 for path,(_,item) in rows.items():result[path]['canonical_blob']=item['git_blob']
 return result
