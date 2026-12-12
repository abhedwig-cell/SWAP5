"""Reuse actual original native63 and admitted62 custody without model replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 raw=git('show',data+':'+path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  b=z.read(row.get('member',name));assert len(b)==row['bytes']and H(b)==row['sha256']
 return z,mf
def predecessor():
 code,cm=archive('9f688b4a15aba785d7a5ca88fc994b15f4e7f109','integration/nomacro-science62/AUDIT/SCIENCE62_CODE_ADMISSION_RAW_V1.zip','22d64c65c0e04256b17750940b55aae638101ec31883a7a0b66e90c3b883da15')
 meta,mm=archive('2b6e495228032f92b6a9e1a75fb135b34dcd648c','integration/nomacro-science62/AUDIT/SCIENCE62_METADATA_SCOPE_V1.zip','750187827eb531f81b2b4c9cc33d0c8383172035731f2ef21bc23cacbad582f7')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='f3c3b5aaa7cd96b130608053b621aee92ed516f8'and m['M']=='cb6928a858e0c40d606ea375a5511f6a0a417408'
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
 retained=json.loads(cb('M.json'));native=retained['bounded_native_prescribed_water_dry_gas_ice_profile_science']
 assert not retained['whole_SWAP_energy_qualified']and not retained['actual_original_B1_heat_defect_established']and not native['whole_SWAP_energy_qualified']
 assert native['original_run_id']==48672592430 and native['actual_scientific_actor']=='f0f12d7eb4abd82b5513d3187f11a45aa16a562f'
 assert native['original_workflow_and_jobs_failed']and native['original_failed_jobs_not_relabelled_PASS']and native['actual_successful_readonly_actor']=='48d3394cd27c21ef7ee18c8202fdba0483a5934a'and native['actual_successful_readonly_run']==48675432581 and native['actual_readonly_jobs_success']==4
 return dict(status='ACTUAL_SCIENCE62_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='9f688b4a15aba785d7a5ca88fc994b15f4e7f109',metadata_data='2b6e495228032f92b6a9e1a75fb135b34dcd648c',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal_after_two_declared_queries=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def native_science():
 data='06497b8d78f60bbc31b03c134d4a0c77823ac462';path='integration/nomacro-science63/RAW/SCIENCE63_NATIVE_INDEPENDENT_COMPLETE_ENERGY_V1.zip';sha='6746281dc61d0991f28aa089701921302696367edc8e7b1beec1298be34bb52e'
 z,mf=archive(data,path,sha)
 def read(name):return z.read(mf['files'][name]['member'])
 r=json.loads(read('INDEPENDENT_ORIGINAL_NATIVE_READ_V1.json'));assert r['status']=='INDEPENDENT_NATIVE_FOUR_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_ENERGY_AND_ATOMIC_OWN_STATE_PASS'and r['bounded_native_four_qualified']and mf['bounded_native_four_qualified']
 sci='ef125d4aae16dbc8f2c21640d106c6783e35717d';reader='5418229455a3a9797cc4f9d7962d850b55cc864f';assert mf['original_scientific_actor']==r['original_scientific_actor']==sci and mf['actual_fresh_reader']==r['actual_reader_source']==reader
 assert r['original_run_id']==mf['original_run_id']==48689017362 and r['original_all_four_jobs_terminal_success']and r['actual_counts']==mf['actual_counts']and r['actual_counts']['accepted_intervals']==128 and r['actual_counts']['actual_leaf_packets']==2624
 assert r['actual_original_component_processes']==32 and r['actual_original_compile_link_commands']==8 and r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']and not r['general_pressure_driven_soil_freezing_qualified']and r['excluded_pair_actual_selections']==0
 for name in mf['files']:
  if name.startswith('actual-reader-method/'):
   p=name.removeprefix('actual-reader-method/');assert read(name)==git('show',reader+':'+p)==git('show','HEAD:'+p),('Changed fresh actual physics method',p)
 metadata={'integration/nomacro-science63/STATUS.json','integration/nomacro-science63/RECOVERY.json'}
 for name,pin in r['source_dependency_sha256'].items():
  b=git('show',sci+':'+name);assert H(b)==pin and read('actual-native-dependency/'+name)==b
  if name not in metadata:assert b==git('show','HEAD:'+name),('Changed qualified actual native dependency',name)
 raw,rawm=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);assert rawm['all_four_workflow_jobs_terminal_success']and rawm['scientific_actor']==sci and not rawm['native_four_qualified']
 api=json.loads(raw.read('ORIGINAL_NATIVE_ARTIFACTS_API_V1.json'))['artifacts'];jobs=json.loads(raw.read('ORIGINAL_NATIVE_JOBS_API_V1.json'))['jobs'];assert len(api)==len(jobs)==4 and all(j['run_id']==48689017362 and j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 limits=dict(local_energy=D.from_float(1e-5),global_energy=D.from_float(1e-5),water_mass=D.from_float(1e-12),gas_mass=D.from_float(1e-12),phase=D.from_float(1e-12),soil_temperature=D('1e-10'),surface_temperature=D('1e-10'),interface=D.from_float(1e-5)/64,actual_staged_surface_energy=D.from_float(1e-5),bare_skin_energy=D.from_float(1e-5)/64)
 contexts=set();allcases=[]
 for v in r['variants']:
  a=next(a for a in api if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip');assert a['workflow_run']['head_sha']==sci and a['workflow_run']['id']==48689017362 and len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
  zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip() is None and set(zz.namelist())==set(v['original_members'])
  for name,pin in v['original_members'].items():b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  build=json.loads(zz.read('component/BUILD.json'));producer=json.loads(zz.read('component/RESULT.json'));execution=json.loads(zz.read('component/EXECUTION.json'));assert build['actual_source']==producer['actual_source']==v['actual_source']==sci and build['compiler_sha256']==v['compiler_sha256']and build['optimization']==v['optimization']
  assert len(execution)==producer['component_processes']==8 and all(e['returncode']==0 for e in execution)and producer['accepted_coupled_intervals']==32 and H(zz.read('component/surface-gas63.exe'))==v['actual_executable_sha256']
  assert [c['cells']for c in v['cases']]==[1,2,4,34]
  for c in v['cases']:
   assert c['actual_binary_source']==sci and len(c['contexts'])==16 and c['counts']['accepted_intervals']==8 and c['counts']['actual_leaf_packets']==16*c['cells']and c['full_native_bytes']==8*(52+9*c['cells'])and c['full_own_cold_words_and_output_members_exact']and c['private_PW31_request_explicitly_reconstructed_from_actual_public_inputs_outputs']
   for key,limit in limits.items():assert D(c['maximum'][key])<=limit
   if c['cells']==2:assert len(c['independent_counterexamples'])==1 and all(c['independent_counterexamples'][0][k]for k in ['equal_opposite_local_errors_with_unchanged_column_sum_refused','gas_stock_and_ports_omission_refused','one_K_wrong_actual_active_gas_donor_refused'])
   allcases.append(c)
  contexts.add((v['compiler_sha256'],v['optimization']))
 assert contexts=={(c,o)for c in ['863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e']for o in ['O0','O2']}
 assert {key:sum(c['counts'][key]for c in allcases)for key in r['actual_counts']}==r['actual_counts']
 return dict(status='ORIGINAL_NATIVE4_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_ENERGY_AND_ATOMIC_OWN_STATE_QUALIFIED',actual_scientific_actor=sci,original_run_id=48689017362,actual_independent_reader=reader,original_all_four_jobs_terminal_success=True,compact_data=data,compact_sha256=sha,original_HTTP_data=r['raw_data'],actual_accepted_profile_intervals=128,actual_accepted_direct_and_retry_leaf_packets=2624,actual_raw_trial_counts=r['actual_counts'],qualified_profile_cells=[1,2,4,34],maximum_by_context=[c['maximum']for c in allcases],all_four_full_parent_native_words_exact_observation=r['all_four_full_parent_native_words_exact_observation'],cross_host_word_equality_not_physical_budget_substitute=True,bounded_native_four_qualified=True,general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_closed_owner_executed=False,new_models=0)
