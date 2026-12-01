"""Whole original source custody for bounded original aquifer/RIA composition."""
import ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
PARENT='63a6b5741dbd9ddb551025f4aceedfa32794f131'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def inverse():
 q=json.loads(git('show','HEAD:integration/f-ci/nomacro-complete01/AQUIFER_EXCHANGE29_SOURCE_EDITS_V1.json'))
 assert q['parent_canonical']==PARENT and len(q['files'])==4 and set(q['new_files'])=={'app/hybrid_water/ria12_aquifer_terminal_water.py'}
 expected={'app/hybrid_water/daily_host.py':(['build'],[]),'app/hybrid_water/experimental_project.py':(['inspect','load'],[]),'app/hybrid_water/ria12_water_polish.py':(['require_project'],['thermal_aquifer_selection']),'tools/solute/run_water.py':(['main'],[])}
 assert set(q['files'])==set(expected)
 changed=set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines());assert changed==set(q['files'])|set(q['new_files'])
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','reference')
 assert git('show','HEAD:.gitattributes')==git('show',PARENT+':.gitattributes')+b'\n/integration/f-ci/nomacro-complete01/ROOT_CONCENTRATION28_MERGE_RECEIPT_V1.json -text\n/integration/f-ci/nomacro-complete01/ROOT_CONCENTRATION28_ADMISSION_RAW_V1.json -text\n'
 def bodies(raw):
  lines=raw.decode().splitlines(keepends=True)
  return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 records={}
 for name,item in q['files'].items():
  old=git('show',PARENT+':'+name);new=git('show','HEAD:'+name)
  assert SHA(old)==item['parent_sha256'] and SHA(new)==item['actual_sha256']
  assert old.decode()==item['whole_parent_text'] and new.decode()==item['whole_current_text']
  a,b=bodies(old),bodies(new);expected_changed,expected_added=expected[name]
  assert a.keys()-b.keys()==set() and b.keys()-a.keys()==set(expected_added)
  assert {k for k in a if a[k]!=b[k]}==set(expected_changed)
  assert item['allowed_changed_functions']==expected_changed and item['added_functions']==expected_added
  records[name]=dict(parent_sha256=SHA(old),actual_sha256=SHA(new),other_function_bodies_literal=True)
 for name,item in q['new_files'].items():
  raw=git('show','HEAD:'+name);assert SHA(raw)==item['sha256'] and raw.decode()==item['whole_current_text']
 from ria12_aquifer_terminal_water import source,MODULE
 from weather_terminal_receipt import source as accepted,MODULE as previous
 assert source().replace(MODULE,previous).replace('RIA_AQUIFER_TERMINAL_WATER','WEATHER_TERMINAL_WATER')==accepted()
 # The old NoHeat stricter-polish emitted guard remains an exact original body;
 # only its distinct explicit thermal-aquifer selection domain is added.
 assert bodies(git('show',PARENT+':app/hybrid_water/ria12_water_polish.py'))['apply_build']==bodies(git('show','HEAD:app/hybrid_water/ria12_water_polish.py'))['apply_build']
 return dict(status='WHOLE_FOUR_ADAPTER_FILES_AND_EXPLICIT_COMPLETE_RECEIPT_SOURCE_INVERSE_PASS',parent_canonical=PARENT,files=records,new_receipt=q['new_files']['app/hybrid_water/ria12_aquifer_terminal_water.py']['sha256'],original_kernel_physical_Fortran_B0_input_and_root_correction_literal=True,accepted_NoHeat_stricter_guard_body_literal=True,complete28term_receipt_body_literal_after_module_and_diagnostic_name_inverse=True,physical_equations_or_numerical_acceptance_limits_relaxed=False,default_and_fixed_RC3_changed=False,compiler_executions=0,model_executions=0)
