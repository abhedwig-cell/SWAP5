"""Explicit actual typed N1 successor; all original FSI35 native oracles mandatory."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tests.nomacro_science67.source_inverse import inverse,PATH
SUCCESSOR='integration/nomacro-science68/FSI35_SOURCE_SUCCESSOR_V1.json'
SUCCESSOR_SHA='b5744bf88acdef5d76a67df95080333738007565681e9b8d25bfeaf0ffe28ea3'
RECORD='integration/f-ci/nomacro-complete01/CANONICAL_LEGACY_FSI35_MACRO_GATED_SOURCE_SUCCESSOR_V2.json'
RECORD_SHA='ecf157f197edab6a6b4dcddefe026c29e5efe6dd3609594a95a5af51f70a3a8f'
H=lambda b:hashlib.sha256(b).hexdigest()
def verified_successor(prior):
 def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
 successor_raw=(ROOT/SUCCESSOR).read_bytes().replace(b'\r\n',b'\n');assert H(successor_raw)==SUCCESSOR_SHA and successor_raw==git('cat-file','blob','HEAD:'+SUCCESSOR)
 successor=json.loads(successor_raw);assert not successor['native_oracles_already_passed'] and not successor['global_DATAQUAL12_waiver'] and not successor['physical_source_changed_by_this_registration']
 actual_headcalc=(ROOT/PATH).read_bytes().replace(b'\r\n',b'\n');assert actual_headcalc==git('show','HEAD:'+PATH)==git('show',successor['actual_scientific_source']+':'+PATH) and H(actual_headcalc)==successor['actual_LF_sha256']
 assert git('rev-parse','HEAD:'+PATH).decode().strip()==successor['actual_git_blob']
 assert H(git('show','HEAD:'+successor['inverse_source']))==successor['inverse_source_sha256'] and git('show','HEAD:'+successor['inverse_source'])==git('show',successor['actual_scientific_source']+':'+successor['inverse_source'])
 registered_headcalc=inverse(actual_headcalc);assert H(registered_headcalc)==successor['restored_LF_sha256'] and registered_headcalc==git('show',successor['restored_source']+':'+PATH)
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
  if name==PATH:
   restored_oid=git('hash-object','--stdin',body=registered_headcalc) if False else hashlib.sha1(b'blob '+str(len(registered_headcalc)).encode()+b'\0'+registered_headcalc).hexdigest().encode()
   assert restored_oid.decode().strip()==pin==git('rev-parse',current['predecessor']+':'+name).decode().strip()
  else:assert git('rev-parse','HEAD:'+name).decode().strip()==pin==git('rev-parse',current['predecessor']+':'+name).decode().strip()
 assert len(current['FSI35_source_inventory'])==29
 assert not q['production_source_files_changed_by_this_work_unit'] and not q['global_DATAQUAL12_waiver'] and not q['native_oracles_already_passed']
 rows=q['source_inventory_overrides'];assert set(rows)=={'src/solver/mod_soil_water_solver_contract.f90','src/legacy/b1_10_port/headcalc.f90','src/adapter/mod_reference_richards_legacy_binding.f90'}
 result={}
 for path,row in rows.items():
  compiled=(ROOT/path).read_bytes().replace(b'\r\n',b'\n');assert compiled==git('cat-file','blob','HEAD:'+path)
  actual=registered_headcalc if path==PATH else compiled
  assert actual==git('cat-file','blob',row['reference']+':'+path) and H(actual)==row['LF_sha256']
  registered_oid=hashlib.sha1(b'blob '+str(len(actual)).encode()+b'\0'+actual).hexdigest();assert registered_oid==row['git_blob']
  previous=git('cat-file','blob',prior['baseline']+':'+path);assert H(previous)==row['prior_LF_sha256']==prior['source_inventory'][path]['LF_sha256']
  assert row['prior_git_blob']==prior['source_inventory'][path]['git_blob']
  restored=actual.decode().splitlines(keepends=True)
  for edit in reversed(row['exact_inverse_line_splices']):
   start,end=edit['new_line_start'],edit['new_line_end'];assert ''.join(restored[start:end])==edit['new']
   restored[start:end]=edit['old'].splitlines(keepends=True)
  assert ''.join(restored).encode()==previous,'Changed exact preexisting source inverse: '+path
  assert row['historical_blob']==prior['registered_successors'][path]['historical_blob']
  if path==PATH:result[path]=(successor['actual_scientific_source'],dict(git_blob=successor['actual_git_blob'],LF_sha256=successor['actual_LF_sha256']))
  else:result[path]=(row['reference'],dict(git_blob=row['git_blob'],LF_sha256=row['LF_sha256']))
 return result

def registered_successors(prior):
 rows=verified_successor(prior);result={p:dict(v) for p,v in prior['registered_successors'].items()}
 for path,(_,item) in rows.items():result[path]['canonical_blob']=item['git_blob']
 return result
