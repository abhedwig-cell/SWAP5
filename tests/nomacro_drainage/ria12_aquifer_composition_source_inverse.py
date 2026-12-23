"""Whole original parent source custody and bounded native composition changes."""
from pathlib import Path
import ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='306589fea3353cde0fe61d04d018d3bf93cef759'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def inverse():
 record=json.loads(git('show','HEAD:integration/f-ci/nomacro-complete01/RIA_AQUIFER27_PHYSICAL_SOURCE_EDITS_V3.json'))
 assert record['parent_canonical']==PARENT and len(record['files'])==3
 provider='app/hybrid_water/ria12_active_aquifer_native.f90'
 assert record['new_immutable_input_provider']==provider
 changed=set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())
 assert changed==set(record['files'])|{provider}
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tools','reference')
 observed={}
 for name,item in record['files'].items():
  raw=git('show','HEAD:'+name);before=git('show',PARENT+':'+name)
  assert SHA(raw)==item['actual_sha256'] and SHA(before)==item['parent_sha256']
  assert raw.decode()==item['whole_current_text'] and before.decode()==item['whole_parent_text']
  def bodies(value):
   lines=value.decode().splitlines(keepends=True)
   return {node.name:''.join(lines[node.lineno-1:node.end_lineno]) for node in ast.parse(value).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
  old,current=bodies(before),bodies(raw);assert old.keys()==current.keys()
  allowed=set(item['allowed_changed_functions'])
  assert allowed<=set(old) and {key for key in old if old[key]!=current[key]}==allowed
  observed[name]=dict(parent_sha256=SHA(before),actual_sha256=SHA(raw),whole_parent_and_current_literal=True,changed_functions=sorted(allowed),all_other_function_bodies_literal=True)
 assert SHA(git('show','HEAD:'+provider))==record['new_provider_sha256']=='a23a6d0437837d5221e8b650b10b3e10d6583a94659c63374419b76a545b735d'
 assert git('show','HEAD:.gitattributes')==git('show',PARENT+':.gitattributes')+b'\n/app/hybrid_water/ria12_active_aquifer_native.f90 text eol=lf\n'
 for key in ['physical_equations_changed','original_AQ_RIA_physical_Fortran_providers_changed','old_zero_aquifer_native_codecs_changed']:assert record[key] is False
 reference_raw=git('show',PARENT+':integration/f-ci/nomacro-complete01/AQUIFER_CORRECTED_REFERENCE.json');reference=json.loads(reference_raw)
 assert reference['status']=='CORRECTED_ORIGINAL_AQUIFER_SOIL_BOX_COMPOUND_REFERENCE_O0_O2_PASS'
 assert reference['step_policy']=='original-aquifer-loss-limited-forward-euler-v1' and reference['safety_factor']==0.9 and reference['chemical_guard_mg_cm2']==1e-10
 helper='src/process/mod_aquifer_solute_reservoir.f90';assert git('show',reference['source_commit']+':'+helper)==git('show','HEAD:'+helper)
 assert SHA(git('show','HEAD:'+helper))==reference['helper_canonical_sha256']=='260e6c62d8bfa285c36c357e3cda57b46a25b43df2dc1408125c7c1592350823'
 return dict(status='WHOLE_THREE_SOURCE_FILES_AND_NEW_IMMUTABLE_INPUT_PROVIDER_EXACT_PHYSICAL_PARENT_UNCHANGED',files=observed,new_provider_sha256=record['new_provider_sha256'],src_tools_reference_literal=True,original_AQ_and_RIA_physical_and_native_Fortran_literal=True,only_new_provider_LF_attribute=True,original_corrected_AQ_reference_source=reference['source_commit'],original_corrected_AQ_reference_record_sha256=SHA(reference_raw),original_corrected_AQ_whole_helper_and_step_policy_literal=True,new_active_exchange_trajectory_coverage_claimed=False,compiler_executions=0,model_executions=0)
