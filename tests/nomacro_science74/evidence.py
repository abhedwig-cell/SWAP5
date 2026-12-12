"""Read immutable actual actors and measured evidence; no closed owner runs."""
import copy,hashlib,io,json,os,subprocess,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science74.current_scope import BASE,ROOT
CODE=dict(data='7eb1a4a49e9d8c503ee903338dc718236be727df',path='integration/nomacro-science73/AUDIT/SCIENCE73_CODE_ADMISSION_RAW_V1.zip',sha256='d728e8ad5fc79ff7a0ab6d2f03d1ec0628955380c8bf7ef58e79564de7c3a642')
META=dict(data='2ef8956a5ea3fe7f2e37f5a3466c6336bd14e801',path='integration/nomacro-science73/AUDIT/SCIENCE73_METADATA_SCOPE_V1.zip',sha256='1fbca54d2ee01b11f8e88db28b8b458dce3146a125674059d5760c0dd03597f9')
def archive(pin):
 a=RetainedArchive(pin)
 if os.environ.get('GITHUB_ACTIONS')=='true':
  refs=sorted({r['retained_data'] for r in a.manifest['files'].values() if 'retained_data' in r})
  missing=[r for r in refs if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 for name in a.manifest['files']:a.read(name)
 return a
def load(a,path):return json.loads(a.read(path))
def commit_bytes(raw,sha,tree):
 assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha
 assert raw.splitlines()[0]==('tree '+tree).encode()
def canonical73():
 code=archive(CODE);meta=archive(META);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 receipt=json.loads(git('show',BASE+':integration/nomacro-science73/CANONICAL_ADMISSION_RECEIPT.json'))
 assert receipt['actual_code_admission']==ca and ca['M']==ma['P']=='e3c422db26919af68fbdf2af742c0f9e10344811' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ca['premerge_guard_observed_zero_exit_before_separate_merge_call'] and ca['hard_guard_observed_tool_chunk']=='da6bda'
 assert ca['bounded_selected_material_energy_qualified'] and ca['bounded_selected_own_rollback_qualified']
 assert ca['original71_failed_Windows_O2_job_still_failure'] and ca['three_original_sanitizer_compiler_censors_still_censored'] and ca['two_first73_process_censors_still_censored']
 assert ca['original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word'] and not ca['native73_whole_cross_opt_bitwise_qualified']
 assert not ca['whole_SWAP_energy_qualified'] and not ca['runtime_robustness_qualified'] and ca['historical_scientific_equivalence']=='NOT_QUALIFIED'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='1f99b5' and meta.manifest['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  commit_bytes(code.read(label+'_RAW_COMMIT73.bin'),ca[label],ca['actual_tree'])
  r=load(code,label+'73.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  commit_bytes(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree'])
  r=load(meta,'METADATA_'+label+'_SCOPE73_V1.json');assert r.pop('actual_metadata_head')==ma[label]
  assert not r['sealed_code_or_science_owner_executed'] and r['compiler_executions']==r['model_executions']==0;scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert reports[0]['bounded_selected_material_energy_qualified'] and reports[0]['bounded_selected_own_rollback_qualified']
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree']
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,
  all_original_failure_censor_pressure_and_runtime_roles_preserved=True,old_closed_owners_executed=False)
def budgets(r):
 assert r['positive_intervals']==6 and r['local_cell_balances']==204 and r['steps']==3
 assert r['local_residues_qualified_for_selected_intervals'] and r['full_energy_qualified_for_selected_intervals'] and r['own_joint_rollback_qualified_at_nonzero_generation']
 assert not r['whole_SWAP_energy_qualified'] and not r['universal_private_rollback_qualified'] and not r['original_B1_heat_defect_established']
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and r['excluded_pair_actual_selections']==0
 assert r['reader_compiler_executions']==r['reader_model_executions']==0
 exact={'bare_top_water':1e-12,'native_water_endpoint':1e-12,'source_input':1e-12,'sink_input':1e-12,'Darcy_gradient':1e-12,'Darcy_face':1e-12,
  'interior_conduction':1e-5/1024,'bottom_Robin':1e-5/1024,'surface_contact':1e-5/1024,'top_conduction':1e-5/1024,'bare_skin_energy':1e-5/1024}
 for key,value in r['maxima'].items():
  if key in exact:limit=exact[key]
  elif key in ['local_energy','whole_energy','cumulative_energy_water_gas_0','cell_cumulative_stock_0']:limit=1e-5
  elif key.startswith(('model_exterior_','model_residual_','origin_residual_','stock_','cumulative_exterior_','native_exterior_increment_','measured_origin_','measured_exterior_','cell_cumulative_increment_')):limit=1e-5/64 if key.endswith('_0') else 1e-12
  else:
   assert key in ['local_water','local_gas','whole_water','whole_gas','cumulative_energy_water_gas_1','cumulative_energy_water_gas_2','cell_cumulative_stock_1','cell_cumulative_stock_2'];limit=1e-12
  assert 0<=value<=limit,(key,value,limit)
 assert len(r['rows'])==6 and len(r['controls'])==3
 for mode in ['hot','cold']:
  rows=[v for v in r['rows'] if v['mode']==mode];assert len(rows)==3
  assert len({v['actual_midpoint_sha256'] for v in rows})==len({v['actual_transport_sha256'] for v in rows})==len({v['actual_temperature_sha256'] for v in rows})==3
 for row in r['rows']:assert 0<=row['material_capacity_rounding_bound_J_m2']<=1e-5/64
def unchanged_report(refined,old):
 a=copy.deepcopy(refined);b=copy.deepcopy(old);a.pop('actual_reader');b.pop('actual_reader')
 for key in ['cell_cumulative_'+p+'_'+str(i) for p in ['increment','stock'] for i in range(3)]:a['maxima'].pop(key)
 assert a==b
def selected74():
 localpin=json.loads(git('show','HEAD:integration/nomacro-science74/LOCAL_MULTISTEP_CUSTODY74_V1.json'))
 nativepin=json.loads(git('show','HEAD:integration/nomacro-science74/NATIVE_ORIGINAL_HTTP_CUSTODY_V1.json'))
 assert localpin['data']=='845c9c95b3fc2a96533177536412e694e463272d' and nativepin['data']=='93be44a43e6075cbf96324744efc2073b14c869b'
 local=archive(localpin);native=archive(nativepin);mf=native.manifest
 assert mf['actual_run']==48893857384 and mf['actual_producer']=='7157f5b73323700b7410288230c81ad6a4c7a078' and mf['refined_independent_reader']=='72924ee863cb77c12bc63f4bf6d0d315f43e8317'
 assert mf['terminal_selected_jobs_success']==4 and mf['native_positive_intervals']==24 and mf['native_local_cell_balances']==816
 assert mf['production_compiles']==0 and mf['exact_production_objects_reused']==172 and mf['actual_driver_compiles']==4 and mf['actual_model_processes']==16
 assert mf['counts']==dict(invalid_reservoir_refusals=12,foreign_material_native_refusals=32,late_outer_heat_refusals_with_successful_inner_solve=4)
 assert not mf['full_native_cross_optimization_bitwise_qualified'] and mf['original71_runtime_failure_unresolved'] and not mf['whole_SWAP_energy_qualified']
 selection=json.loads(git('show','HEAD:tests/nomacro_science74/SELECT_NATIVE74.json'));models=selection['model_source_sha256']
 assert len(models)==44 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for path,sha in models.items():assert H(native.read('actual-production-source/'+path))==sha
 assert git('show','HEAD:tests/nomacro_science74/read74.py')==native.read('actual-reader-source/tests/nomacro_science74/read74.py')
 refinement=load(native,'actual-reader-source/integration/nomacro-science74/CUMULATIVE_CELL_READER_REFINEMENT_V1.json')
 new=native.read('actual-reader-source/tests/nomacro_science74/read74.py');old=native.read('actual-producer-source/tests/nomacro_science74/read74.py');extra=refinement['extra_source_block'].encode()
 assert H(new)==refinement['result_reader_sha256'] and H(old)==refinement['source_reader_sha256'] and new.count(extra)==1 and new.replace(extra,b'',1)==old
 api=load(native,'audit/ORIGINAL_ARTIFACTS74.json');run=load(native,'audit/ORIGINAL_RUN74.json');jobs=load(native,'audit/ORIGINAL_JOBS74.json')
 assert run['status']=='completed' and run['conclusion']=='success' and len(jobs['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs['jobs'])
 results=[]
 for a in api['artifacts']:
  id=a['id'];raw=native.read('original-http/'+str(id)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest']
  assert a['workflow_run']['id']==48893857384 and a['workflow_run']['head_sha']==mf['actual_producer']
  z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for path,row in mf['original_HTTP_members'][str(id)].items():
   b=z.read(path);assert len(b)==row['bytes'] and H(b)==row['sha256']
  build=json.loads(z.read('BUILD.json'));assert build['actual_source']==mf['actual_producer'] and build['production_sources']=={p:sha for p,sha in models.items() if not p.startswith('tests/')}
  assert build['actual_compiles']==build['actual_links']==1 and build['actual_model_processes']==4 and len(build['reused_objects'])==43
  assert all(e['returncode']==0 for e in build['events'])
  initial=load(native,'audit/FRESH_NATIVE74_'+str(id)+'.json');assert initial==json.loads(z.read('PRODUCER_INDEPENDENT_READ74.json'))
  refined=load(native,'audit/REFINED_NATIVE74_'+str(id)+'.json');budgets(refined);unchanged_report(refined,initial)
  assert refined['actual_reader']==mf['refined_independent_reader'] and refined['actual_producer']==mf['actual_producer']
  for step in range(1,4):
   prefix='step'+str(step)+'-';assert z.read('hot/'+prefix+'before.bin')==z.read('cold_step'+str(step)+'/'+prefix+'before.bin')
   assert z.read('hot/'+prefix+'accepted.bin')==z.read('cold_step'+str(step)+'/'+prefix+'accepted.bin')==z.read('cold_step'+str(step)+'/'+prefix+'terminal-cold.bin')
  before=z.read('hot/step2-before.bin')
  for path in ['late-refusal-after.bin']+['negative-'+str(i)+'-after.bin' for i in range(1,4)]+['foreign-material-'+str(i)+'-after.bin' for i in range(1,9)]:assert z.read('hot/step2-'+path)==before
  results.append(dict(id=id,name=a['name'],original_HTTP_sha256=H(raw),optimization=build['optimization'],positive_intervals=6,local_cell_balances=204,maxima=refined['maxima']))
 for opt in ['O0','O2']:
  refined=load(native,'audit/REFINED_'+opt+'.json');old=load(local,'audit/INDEPENDENT_'+opt+'_READ74_V1.json');budgets(refined);unchanged_report(refined,old)
 comparison=load(native,'audit/NATIVE_COMPLETE_IMAGE_COMPARISON74_V1.json');typed=load(native,'audit/NATIVE_TYPED_DIFFERENCE74_V1.json')
 assert not comparison['complete_cross_optimization_bitwise_qualified'] and comparison['all_within_actor_hot_and_each_process_cold_equal']
 assert [(p['equal_images'],len(p['different_images'])) for p in comparison['pairs']]==[(3,25),(28,0),(28,0),(3,25)]
 assert {w['zero_based_word'] for p in comparison['pairs'] for f in p['different_images'] for w in f['different_words']}=={251,502,520}
 assert typed['maximum_later_energy_integral_difference_J_m2']==4.263256414560601e-14 and typed['binary64_temperature_and_water_endpoints_equal_after_first_interval']
 assert len(comparison['unchanged_first_intervals'])==4 and all(v['complete_first_interval_native_images_literal'] for v in comparison['unchanged_first_intervals'])
 return dict(local_custody=localpin,native_custody=nativepin,native_actors=results,native_positive_intervals=24,native_local_cell_balances=816,
  actual_local_and_cumulative_cell_energy_water_gas_budgets_pass=True,nonzero_generation_refusal_retry_stale_and_each_process_cold_complete_images_exact=True,
  first_original73_native_intervals_literal=True,full_native_cross_optimization_bitwise_qualified=False,
  original_pressure_one_ULP_and_later_typed_energy_integral_low_words_preserved=True,whole_SWAP_energy_qualified=False)
