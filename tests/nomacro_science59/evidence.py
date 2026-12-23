"""Reuse actual original native59 and admitted58 custody without model replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='770aab9ca3f985e45113a7813b1f90bccbad2c4d';PATH='integration/nomacro-science59/RAW/SCIENCE59_NATIVE_INDEPENDENT_QUALIFICATION_V1.zip';SHA='ae56f16fd1c6409320041d3bb6982993eb28ef1c9de609d60585cc4994464075'
SCI='fcfe49d63061ee31a3a0c46e6dca7b7b12cdb30b';READER='c6b5d54edd1bbf02aea780fffcf69e0c6f504edb'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 raw=git('show',data+':'+path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  b=z.read(row.get('member',name));assert len(b)==row['bytes']and H(b)==row['sha256']
 return z,mf
def predecessor():
 code,cm=archive('bc089f34f015ac4e8463607a6647a68de8e6a443','integration/nomacro-science58/AUDIT/SCIENCE58_CODE_ADMISSION_RAW_V1.zip','d2abd0b9df02cfffb73d641de674a1ae01f92390e00c96307836b5f8f2512c19')
 meta,mm=archive('6c3a214e4f2e24a126092a89975d2ed8a5861de9','integration/nomacro-science58/AUDIT/SCIENCE58_METADATA_SCOPE_V1.zip','813b648be1ac54b444a1548681b426add5696ae406098daa3c34ab4e2a74b2af')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='aed586fbd6182cc82e348bd3ea22e7cb886d468b'and m['M']=='a660fc2757aab91b0aac9637b6d2c1a56c6a650d'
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
 retained=json.loads(cb('M.json'));native=retained['bounded_native_open_soil_full_energy_science']
 assert not retained['whole_SWAP_energy_qualified']and not retained['actual_original_B1_heat_defect_established']and not native['whole_SWAP_energy_qualified']
 assert native['original_run_id']==48592303022 and native['actual_scientific_actor']=='cf16dc55ada061367bb24e0d2468f61e8f2f1b4d'
 assert retained['parallel_admitted_macro_table12']['canonical_metadata']=='2f3bebe640462401bc34a7b05c2f8881a021b61c'
 return dict(status='ACTUAL_SCIENCE58_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='bc089f34f015ac4e8463607a6647a68de8e6a443',metadata_data='6c3a214e4f2e24a126092a89975d2ed8a5861de9',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal_after_two_declared_queries=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def native_science():
 z,mf=archive(DATA,PATH,SHA)
 def read(name):return z.read(mf['files'][name]['member'])
 r=json.loads(read('INDEPENDENT_NATIVE_V1.json'))
 assert mf['original_scientific_actor']==r['original_scientific_actor']==SCI and mf['actual_fresh_reader']==r['actual_reader_source']==READER
 assert mf['bounded_two_cell_prescribed_liquid_flux_full_thermal_interface_and_atomic_state_native_four_qualified']and r['status']=='INDEPENDENT_NATIVE_FOUR_COUPLED_TWO_CELL_THERMAL_AND_ATOMIC_STATE_PASS'
 assert r['original_run_id']==48614157135 and r['actual_component_processes']==8 and r['actual_accepted_coupled_thermal_intervals']==32 and r['actual_parent_trial_calls']==208 and r['actual_compile_link_commands']==4
 assert r['actual_parent_refusals']==144 and r['actual_native_refusals']==136 and r['actual_stale_commit_refusals']==32 and r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']and not r['general_pressure_driven_soil_freezing_qualified']
 for name in ('read_native.py','native_variant.py','NATIVE_READER_DERIVATION_V1.json','read.py','driver59.py','run.py','native_run.py','portable.py','NATIVE_DERIVATION_V1.json'):
  old=git('show',READER+':tests/nomacro_science59/'+name);assert read('method/'+name)in(old,old.replace(b'\n',b'\r\n'))and old==git('show','HEAD:tests/nomacro_science59/'+name),('Changed independent science method',name)
 metadata={'integration/nomacro-science59/STATUS.json','integration/nomacro-science59/RECOVERY.json'};deps=r['source_dependency_sha256']
 for name,pin in deps.items():
  b=git('show',SCI+':'+name);assert H(b)==pin and read('actual_reader_dependency/'+name)==b
  if name not in metadata:assert git('show','HEAD:'+name)==b,('Changed qualified physical/native dependency',name)
 for name in ('tests/nomacro_science58/read.py','tests/nomacro_science57/packet.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/driver.py'):assert read('pure_observer_dependency/'+name)==git('show','HEAD:'+name)
 raw,m=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);apis=json.loads(raw.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(raw.read('ORIGINAL_JOBS_API.json'));assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 compilers=set();reports=[]
 for v in r['variants']:
  a=next(a for a in apis if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip')
  assert a['workflow_run']['head_sha']==SCI and a['workflow_run']['id']==48614157135 and len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
  zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip()is None and set(zz.namelist())==set(v['original_members'])
  for name,pin in v['original_members'].items():
   b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  p=json.loads(zz.read('component/RESULT.json'));assert p['actual_source']==SCI and p['parent_trial_calls']==52 and p['accepted_coupled_thermal_intervals']==8 and p['actual_parent_refusals']==36 and p['actual_native_refusals']==34 and p['actual_stale_commit_refusals']==8
  assert len(v['contexts'])==8 and v['atomic_rollback_direct_retry_and_full_native_cold_exact']and v['all_complete_parent_and_actual_child_caloric_packets_independently_read']
  limits=dict(phase=D.from_float(1e-12),mass=D.from_float(1e-12),global_mass=D.from_float(1e-12),stock_query_mass=D.from_float(1e-12),local_energy=D.from_float(1e-5),global_energy=D.from_float(1e-5),stock_query_energy=D.from_float(1e-5),temperature=D('1e-10'),interface=D.from_float(1e-5)/64)
  for key,limit in limits.items():assert D(v['maximum'][key])<=limit
  compilers.add((v['compiler_sha256'],v['optimization']));reports.append(dict(original_HTTP_id=a['id'],original_HTTP_sha256=v['original_HTTP_sha256'],compiler_sha256=v['compiler_sha256'],optimization=v['optimization'],maximum=v['maximum'],actual_child_trial_calls=v['actual_child_trial_calls']))
 assert compilers=={(c,o)for c in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')for o in('O0','O2')}and sum(v['actual_child_trial_calls']for v in r['variants'])==r['actual_child_trial_calls']
 return dict(status='ORIGINAL_NATIVE4_TWO_CELL_PRESCRIBED_LIQUID_FULL_THERMAL_INTERFACE_AND_ATOMIC_STATE_QUALIFIED',actual_scientific_actor=SCI,original_run_id=48614157135,actual_independent_reader=READER,compact_data=DATA,compact_sha256=SHA,original_HTTP_data=r['raw_data'],original_reports=reports,semantic_dependencies=len(deps)-len(metadata),old_closed_owner_executed=False,new_models=0,all_four_full_parent_and_child_native_words_exact=r['all_four_full_parent_and_child_native_words_exact'],general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
