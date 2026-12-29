"""Reuse actual original native60 and admitted59 custody without model replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='6384709873e7a88d8b241b1485a8e40b6ee86c62';PATH='integration/nomacro-science60/RAW/SCIENCE60_NATIVE_INDEPENDENT_QUALIFICATION_V1.zip';SHA='b6ede4ec4123339aa5eafe480d3df1f1756c89d05e536fbee4f88e28c8095a9c'
SCI='d83e1721f8cd3c3cfbfabd25a49b647370066450';READER='c9f5bf4e511df6c7e78e797643d73d88f3345b51'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 raw=git('show',data+':'+path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  b=z.read(row.get('member',name));assert len(b)==row['bytes']and H(b)==row['sha256']
 return z,mf
def predecessor():
 code,cm=archive('f7d3642dd557cd5ab26ec0794a06f5e49b26096f','integration/nomacro-science59/AUDIT/SCIENCE59_CODE_ADMISSION_RAW_V1.zip','4a2e81c37b5366e9555c659798150eb779a701c02ec5fd3709ba78cbc36a46f8')
 meta,mm=archive('d8751ddf2e2c005c7cf0e6073ee4ece33abfe786','integration/nomacro-science59/AUDIT/SCIENCE59_METADATA_SCOPE_V1.zip','039b615e4af88b125fa68116e29719b0e664ad0663728696448e15581a94251a')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='757f272351d362424c5f535804186d66ebd7f2dc'and m['M']=='bd4430d21d9cbb411c68ae9c4c892f8d8c69def4'
 assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5 and a['premerge_guard_observed_zero_exit_before_separate_merge_call']and m['premerge_guard_observed_zero_exit_before_separate_merge_call']and a['original_PR_HTTP_equals_genuine_S']and a['original_canonical_HTTP_equals_actual_M']
 def cb(name):return code.read(cm['files'][name]['member'])
 def mb(name):return meta.read(mm['files'][name]['member'])
 reports=[];mrs=[]
 for label in('C','S','M'):
  assert cb(label+'_RAW_COMMIT.bin')==git('cat-file','commit',a[label]);assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
  r=json.loads(cb(label+'.json'));assert r.pop('actual_head')==a[label]and r['scope'].pop('actual_head')==a[label];reports.append(r)
  assert mb('METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label]);r=json.loads(mb('METADATA_'+label+'.json'));assert r.pop('actual_metadata_head')==m[label];mrs.append(r)
  assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
 assert reports[0]==reports[1]==reports[2]and mrs[0]==mrs[1]==mrs[2]
 for actors in(a,m):
  for label in('S','M'):assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
 retained=json.loads(cb('M.json'));native=retained['bounded_native_coupled_thermal_and_atomic_state_science']
 assert not retained['whole_SWAP_energy_qualified']and not retained['actual_original_B1_heat_defect_established']and not native['whole_SWAP_energy_qualified']
 assert native['original_run_id']==48614157135 and native['actual_scientific_actor']=='fcfe49d63061ee31a3a0c46e6dca7b7b12cdb30b'
 return dict(status='ACTUAL_SCIENCE59_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='f7d3642dd557cd5ab26ec0794a06f5e49b26096f',metadata_data='d8751ddf2e2c005c7cf0e6073ee4ece33abfe786',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal_after_two_declared_queries=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def native_science():
 z,mf=archive(DATA,PATH,SHA)
 def read(name):return z.read(mf['files'][name]['member'])
 r=json.loads(read('INDEPENDENT_NATIVE_V1.json'))
 flag='bounded_staged_surface_atmosphere_prescribed_liquid_frozen_column_full_thermal_and_atomic_state_native_four_qualified'
 assert mf['original_scientific_actor']==r['original_scientific_actor']==SCI and mf['actual_fresh_reader']==r['actual_reader_source']==READER
 assert mf[flag]and r[flag]and r['status']=='INDEPENDENT_NATIVE_FOUR_STAGED_SURFACE_ATMOSPHERE_FROZEN_COLUMN_FULL_THERMAL_AND_ATOMIC_STATE_PASS'
 assert r['original_run_id']==48635888392 and r['actual_component_processes']==8 and r['actual_accepted_coupled_intervals']==32 and r['actual_compile_link_commands']==4
 assert r['actual_raw_trial_counts']==dict(parent_trials=180,phase_calls=328,soil_calls=404,soil_cell_calls=3136,bare_evaluations=3312,atmosphere_queries=4112,caloric_queries=4232)
 assert r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']and not r['general_pressure_driven_soil_freezing_qualified']and r['excluded_pair_actual_selections']==0
 for name in ('read_native.py','native_variant.py','NATIVE_READER_DERIVATION_V1.json','read.py','driver60.py','run.py','native_run.py','portable.py','NATIVE_DERIVATION_V1.json','physics.py','PHYSICAL_OBSERVER_DERIVATION_V1.json'):
  old=git('show',READER+':tests/nomacro_science60/'+name);assert read('method/'+name)in(old,old.replace(b'\n',b'\r\n'))and old==git('show','HEAD:tests/nomacro_science60/'+name),('Changed independent science method',name)
 metadata={'integration/nomacro-science60/STATUS.json','integration/nomacro-science60/RECOVERY.json'};deps=r['source_dependency_sha256']
 for name,pin in deps.items():
  b=git('show',SCI+':'+name);assert H(b)==pin and read('actual_reader_dependency/'+name)==b
  if name not in metadata:assert git('show','HEAD:'+name)==b,('Changed qualified physical/native dependency',name)
 for name in ('tests/nomacro_science58/read.py','tests/nomacro_science57/packet.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/driver.py'):assert read('pure_observer_dependency/'+name)==git('show','HEAD:'+name)
 raw,m=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);apis=json.loads(raw.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(raw.read('ORIGINAL_JOBS_API.json'));assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 compilers=set();reports=[]
 for v in r['variants']:
  a=next(a for a in apis if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip')
  assert a['workflow_run']['head_sha']==SCI and a['workflow_run']['id']==48635888392 and len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
  zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip()is None and set(zz.namelist())==set(v['original_members'])
  for name,pin in v['original_members'].items():
   b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  p=json.loads(zz.read('component/RESULT.json'));assert p['actual_source']==SCI
  assert len(v['contexts'])==8 and v['actual_raw_trial_counts']['parent_trials']==45 and v['full_688byte_parent_and_nested_soil_own_cold_exact']and v['all_real_late_phase_soil_bare_strict_refusals_and_native_targets_exact']and v['all_surface_stage_and_soil_caloric_ledgers_independently_read']
  assert v['private_PW31_thermal_request_explicitly_reconstructed_from_actual_public_inputs_outputs']
  limits=dict(phase=D.from_float(1e-12),mass=D.from_float(1e-12),global_mass=D.from_float(1e-12),local_energy=D.from_float(1e-5),global_energy=D.from_float(1e-5),soil_temperature=D('1e-10'),surface_temperature=D('1e-10'),interface=D.from_float(1e-5)/64,actual_staged_surface_energy=D.from_float(1e-5),bare_skin_energy=D.from_float(1e-5)/64)
  for key,limit in limits.items():assert D(v['maximum'][key])<=limit
  compilers.add((v['compiler_sha256'],v['optimization']));reports.append(dict(original_HTTP_id=a['id'],original_HTTP_sha256=v['original_HTTP_sha256'],compiler_sha256=v['compiler_sha256'],optimization=v['optimization'],maximum=v['maximum'],actual_raw_trial_counts=v['actual_raw_trial_counts']))
 assert compilers=={(c,o)for c in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')for o in('O0','O2')}
 assert {key:sum(v['actual_raw_trial_counts'][key]for v in r['variants'])for key in r['actual_raw_trial_counts']}==r['actual_raw_trial_counts']
 return dict(status='ORIGINAL_NATIVE4_STAGED_SURFACE_ATMOSPHERE_PRESCRIBED_LIQUID_FROZEN_COLUMN_FULL_THERMAL_AND_ATOMIC_STATE_QUALIFIED',actual_scientific_actor=SCI,original_run_id=48635888392,actual_independent_reader=READER,compact_data=DATA,compact_sha256=SHA,original_HTTP_data=r['raw_data'],original_reports=reports,semantic_dependencies=len(deps)-len(metadata),old_closed_owner_executed=False,new_models=0,all_four_full_parent_and_nested_soil_native_words_exact=r['all_four_full_parent_and_nested_soil_native_words_exact'],actual_accepted_coupled_intervals=32,actual_raw_trial_counts=r['actual_raw_trial_counts'],general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
