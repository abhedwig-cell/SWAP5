"""Reuse actual original native61 and admitted60 custody without model replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='63381a25e6c081b5c94947aecb407d7ecdabca2f';PATH='integration/nomacro-science61/RAW/SCIENCE61_NATIVE_INDEPENDENT_QUALIFICATION_V1.zip';SHA='2e0ad8515ad6bb646cb0b12f295481a1607d228a826e5a77df1e2a85ae70f57e'
SCI='239c0794df5416cddab0acaf079f47140507a768';READER='3b5f1b038535f383fc1723ae7e238eb3d0cd7d5e'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 raw=git('show',data+':'+path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  b=z.read(row.get('member',name));assert len(b)==row['bytes']and H(b)==row['sha256']
 return z,mf
def predecessor():
 code,cm=archive('1d159db925ebca5d2ea4cdc73f29fd70458d5531','integration/nomacro-science60/AUDIT/SCIENCE60_CODE_ADMISSION_RAW_V1.zip','a2f2b083d0b45483b189fc60eb8c1e2118e4a485b89e482e6e13a36c99de33b4')
 meta,mm=archive('4015c806941abf8cae1917e3f63c233dc37b9671','integration/nomacro-science60/AUDIT/SCIENCE60_METADATA_SCOPE_V1.zip','9be10dad2e03e7f5df11336f55df406bd4efe655d53d00ae168cf8c28d1725e4')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='44eeb87b9c3080344f82eece74d479e4a71d09a4'and m['M']=='4fbb67ab986fefae575e744a61038f453ee41bc2'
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
 retained=json.loads(cb('M.json'));native=retained['bounded_native_staged_surface_frozen_thermal_and_atomic_state_science']
 assert not retained['whole_SWAP_energy_qualified']and not retained['actual_original_B1_heat_defect_established']and not native['whole_SWAP_energy_qualified']
 assert native['original_run_id']==48635888392 and native['actual_scientific_actor']=='d83e1721f8cd3c3cfbfabd25a49b647370066450'
 return dict(status='ACTUAL_SCIENCE60_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='1d159db925ebca5d2ea4cdc73f29fd70458d5531',metadata_data='4015c806941abf8cae1917e3f63c233dc37b9671',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal_after_two_declared_queries=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def native_science():
 z,mf=archive(DATA,PATH,SHA)
 def read(name):return z.read(mf['files'][name]['member'])
 r=json.loads(read('INDEPENDENT_NATIVE_V1.json'));flag='bounded_variable_profile_every_leaf_prescribed_liquid_full_thermal_and_atomic_state_native_four_qualified'
 assert mf['original_scientific_actor']==r['original_scientific_actor']==SCI and mf['actual_fresh_reader']==r['actual_reader_source']==READER
 assert mf[flag]and r[flag]and r['status']=='INDEPENDENT_NATIVE_FOUR_VARIABLE_PROFILE_EVERY_LEAF_FULL_THERMAL_AND_ATOMIC_STATE_PASS'
 assert r['original_run_id']==48654881899 and r['actual_component_processes']==24 and r['actual_accepted_profile_intervals']==96 and r['actual_accepted_direct_and_retry_leaf_packets']==448 and r['actual_compile_link_commands']==4
 assert r['actual_raw_trial_counts']['parent_trials']==612 and r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']and not r['general_pressure_driven_soil_freezing_qualified']and r['excluded_pair_actual_selections']==0
 methods=('read_native.py','native_variant.py','NATIVE_READER_DERIVATION_V1.json','read.py','driver61.py','run.py','native_run.py','portable.py','NATIVE_DERIVATION_V1.json','physics.py','PHYSICAL_OBSERVER_DERIVATION_V1.json','READONLY_LEAF_VISIBILITY_V1.json','DRIVER_DERIVATION_V1.json')
 for name in methods:
  b=git('show',READER+':tests/nomacro_science61/'+name);assert read('method/'+name)in(b,b.replace(b'\n',b'\r\n'))and b==git('show','HEAD:tests/nomacro_science61/'+name),('Changed independent science method',name)
 metadata={'integration/nomacro-science61/STATUS.json','integration/nomacro-science61/RECOVERY.json'};deps=r['source_dependency_sha256']
 for name,pin in deps.items():
  b=git('show',SCI+':'+name);assert H(b)==pin and read('actual_reader_dependency/'+name)==b
  if name not in metadata:assert git('show','HEAD:'+name)==b,('Changed qualified physical/native dependency',name)
 for name in('tests/nomacro_science60/read.py','tests/nomacro_science59/read.py','tests/nomacro_science57/driver57.py','tests/nomacro_science58/read.py','tests/nomacro_science57/packet.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/driver.py'):assert read('pure_observer_dependency/'+name)==git('show','HEAD:'+name)
 raw,m=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);apis=json.loads(raw.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(raw.read('ORIGINAL_JOBS_API.json'));assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 limits=dict(phase=D.from_float(1e-12),mass=D.from_float(1e-12),global_mass=D.from_float(1e-12),local_energy=D.from_float(1e-5),global_energy=D.from_float(1e-5),soil_temperature=D('1e-10'),surface_temperature=D('1e-10'),interface=D.from_float(1e-5)/64,actual_staged_surface_energy=D.from_float(1e-5),bare_skin_energy=D.from_float(1e-5)/64,actual_leaf_local_energy=D.from_float(1e-5),actual_leaf_global_energy=D.from_float(1e-5),actual_leaf_interface=D.from_float(1e-5)/64)
 compilers=set();reports=[];allcases=[]
 for v in r['variants']:
  a=next(a for a in apis if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip')
  assert a['workflow_run']['head_sha']==SCI and a['workflow_run']['id']==48654881899 and len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
  zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip()is None and set(zz.namelist())==set(v['original_members'])
  for name,pin in v['original_members'].items():
   b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  producer=json.loads(zz.read('component/RESULT.json'));assert producer['actual_source']==SCI and producer['accepted_coupled_intervals']==24 and producer['parent_trials_with_original_observation_files']==153 and producer['component_processes']==6
  assert[c['cells']for c in v['cases']]==[1,2,4];cases=[]
  for c in v['cases']:
   n=c['cells'];assert len(c['contexts'])==8 and c['actual_raw_trial_counts']['parent_trials']=={1:50,2:51,4:52}[n]and c['actual_accepted_direct_and_retry_leaf_packets']==16*n
   assert c['full_parent_native_bytes']==8*(42+22*n)and c['full_parent_and_every_leaf_native_own_cold_exact']and c['all_actual_late_last_and_selected_middle_soil_refusals_exact']and c['all_actual_leaf_parent_and_surface_caloric_ledgers_independently_read']and c['private_PW31_thermal_request_explicitly_reconstructed_from_actual_public_inputs_outputs']
   for key,limit in limits.items():assert D(c['maximum'][key])<=limit
   cases.append(dict(cells=n,maximum=c['maximum'],actual_raw_trial_counts=c['actual_raw_trial_counts'],actual_accepted_direct_and_retry_leaf_packets=c['actual_accepted_direct_and_retry_leaf_packets']));allcases.append(c)
  compilers.add((v['compiler_sha256'],v['optimization']));reports.append(dict(original_HTTP_id=a['id'],original_HTTP_sha256=v['original_HTTP_sha256'],compiler_sha256=v['compiler_sha256'],optimization=v['optimization'],cases=cases))
 assert compilers=={(c,o)for c in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')for o in('O0','O2')}
 assert{key:sum(c['actual_raw_trial_counts'][key]for c in allcases)for key in r['actual_raw_trial_counts']}==r['actual_raw_trial_counts']and sum(c['actual_accepted_direct_and_retry_leaf_packets']for c in allcases)==448
 return dict(status='ORIGINAL_NATIVE4_VARIABLE_PROFILE_EVERY_LEAF_PRESCRIBED_LIQUID_FULL_THERMAL_AND_ATOMIC_STATE_QUALIFIED',actual_scientific_actor=SCI,original_run_id=48654881899,actual_independent_reader=READER,compact_data=DATA,compact_sha256=SHA,original_HTTP_data=r['raw_data'],original_reports=reports,semantic_dependencies=len(deps)-len(metadata),old_closed_owner_executed=False,new_models=0,all_four_full_parent_and_every_leaf_native_words_exact=r['all_four_full_parent_and_every_leaf_native_words_exact'],actual_accepted_profile_intervals=96,actual_accepted_direct_and_retry_leaf_packets=448,actual_raw_trial_counts=r['actual_raw_trial_counts'],qualified_manufactured_profile_cells=[1,2,4],general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
