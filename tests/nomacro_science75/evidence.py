"""Read immutable actual74 admission and bounded75 measured evidence as data."""
import copy,hashlib,io,json,os,subprocess,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.current_scope import BASE,ROOT,QUALIFIED_SOURCE
CODE=dict(data='307d5131ec749ad038f071457ffbba049decb8e5',path='integration/nomacro-science74/AUDIT/SCIENCE74_CODE_ADMISSION_RAW_V1.zip',sha256='8cb422360c0c2393b030c632bbb90c306298b992faa68cb42d3df2beebb72cd8')
META=dict(data='3406bedbc15e4dcb93ad7d195e7a6a7f0e008491',path='integration/nomacro-science74/AUDIT/SCIENCE74_METADATA_SCOPE_V1.zip',sha256='29aac83fe5947f111fc0b90c3063502426d4729a584fe8b22702e520bfa5915b')
EXPECTED={'PROVIDER_CUSTODY_V1.json':'1c2a8d6759fcab38dbdc6bc2460da72bae02041f','COLD_LOCAL_CUSTODY_V1.json':'f1ddbb66e58bc59acb175aab21caea22cf42beee','INTERNAL_WARM_CUSTODY_V1.json':'3434aceafa6a0f8074fb66d5cfd2f6a8488ba25a','NATIVE_ORIGINAL_HTTP_CUSTODY_V1.json':'7c49fad64bc4fd12e902ced263f71179b1aa2b20'}

def archive(pin):
 a=RetainedArchive(pin)
 if os.environ.get('GITHUB_ACTIONS')=='true':
  refs=sorted({r['retained_data'] for r in a.manifest['files'].values() if 'retained_data' in r})
  missing=[r for r in refs if subprocess.run(['git','cat-file','-e',r+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
 for name in a.manifest['files']:a.read(name)
 return a
def load(a,path):return json.loads(a.read(path))
def raw_commit(body,sha,tree):
 assert hashlib.sha1(b'commit '+str(len(body)).encode()+b'\0'+body).hexdigest()==sha
 assert body.splitlines()[0]==('tree '+tree).encode()

def canonical74():
 code=archive(CODE);meta=archive(META);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 receipt=json.loads(git('show',BASE+':integration/nomacro-science74/CANONICAL_ADMISSION_RECEIPT.json'))
 assert receipt['actual_code_admission']==ca and ca['M']==ma['P']=='2e0cd1bb178781532371e163b01cad4d178277c5' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ca['premerge_guard_observed_zero_exit_before_separate_merge_call'] and ca['hard_guard_observed_tool_chunk']=='42e450'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='dcd116' and meta.manifest['separate_later_merge_performed']
 assert ca['bounded_selected_material_energy_qualified'] and ca['bounded_selected_cumulative_cell_energy_qualified'] and ca['bounded_selected_own_rollback_qualified']
 for key in ['original71_failed_Windows_O2_job_still_failure','three_original_sanitizer_compiler_censors_still_censored','two_first73_process_censors_still_censored','original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word','later_native_energy_integral_low_words_explicitly_preserved']:assert ca[key]
 for key in ['native74_whole_cross_opt_bitwise_qualified','whole_SWAP_energy_qualified','runtime_robustness_qualified','universal_private_rollback_qualified','original_B1_heat_defect_established']:assert ca[key] is False
 assert ca['historical_scientific_equivalence']=='NOT_QUALIFIED'
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT74.bin'),ca[label],ca['actual_tree'])
  r=load(code,label+'74.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree'])
  r=load(meta,'METADATA_'+label+'_SCOPE74_V1.json');assert r.pop('actual_metadata_head')==ma[label]
  assert not r['sealed_code_or_science_owner_executed'] and r['compiler_executions']==r['model_executions']==0;scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree'] and git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,all_original_failure_censor_pressure_and_integral_roles_preserved=True,old_closed_owners_executed=False)

def budgets(r):
 assert r['status']=='BOUNDED_COLD_REFERENCE_PG62_INDEPENDENT_LOCAL_READ_PASS'
 assert r['counts']==dict(committed_intervals=12,local_cells=18,cold_native_image_pairs=12,stale_refusals=12,forged_refusals=36,late_donor_refusals=2,exact_direct_retry_images=2)
 assert r['bounded_manufactured_cold_profile_locally_qualified'] and r['fixed_budgets']==dict(energy_J_m2=1e-5,water_gas_kg_m2=1e-12,unchanged=True)
 for key in ['whole_SWAP_energy_qualified','production_B1_heat_defect_established','temporal_convergence_qualified','actual_surface_atmosphere_cold_coupling_qualified','actual_original_frozen_material_transport_qualified']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and r['excluded_pair_actual_selections']==0
 energy={'local_complete_energy','local_cumulative_complete_energy','column_complete_interval_energy','column_cumulative_complete_energy'}
 fractions={'caloric_u0_rounding':1e-5/64,'caloric_u1_rounding':1e-5/64,'interior_donor_and_conduction_consistency':1e-5/1024,'actual_complete_exterior_energy':1e-5/64}
 assert len(r['maxima'])==20
 for key,value in r['maxima'].items():assert 0<=value<=(1e-5 if key in energy else fractions.get(key,1e-12)),(key,value)
 assert len(r['rows'])==12

def selected75():
 retained={}
 for name,expected in EXPECTED.items():
  pin=json.loads(git('show','HEAD:integration/nomacro-science75/'+name));assert pin['data']==expected
  retained[name]=archive(pin)
 component=retained['PROVIDER_CUSTODY_V1.json'];local=retained['COLD_LOCAL_CUSTODY_V1.json'];inner=retained['INTERNAL_WARM_CUSTODY_V1.json'];native=retained['NATIVE_ORIGINAL_HTTP_CUSTODY_V1.json']
 assert component.manifest['original_first_O0_O2_components_failed'] and component.manifest['actual_Reference_model_steps']==0
 # Metadata inspection added later; every originally qualified callback body
 # remains literal, so the small original provider evidence is reused as data.
 path='src/solver/mod_frozen_liquid_hydraulics75.f90';body=git('show','HEAD:'+path)
 begin=body.index(b' subroutine inspect_frozen_binding75(');end=body.index(b' end subroutine\n',begin)+len(b' end subroutine\n')
 body=body[:begin]+body[end:];line=b' public::inspect_frozen_binding75\n';assert body.count(line)==1;body=body.replace(line,b'',1)
 assert body==component.read('corrected-producer-source/'+path)
 lm=local.manifest;assert lm['original_compile_failure_still_failed'] and lm['original_first_invalid_low_word_negative_control_still_failed'] and lm['accepted_main_qualification_intervals']==24
 for opt in ['O0','O2']:
  r=load(local,'audit/COLD_'+opt+'_READ75_V1.json');budgets(r)
  assert r['actual_producer']=='06edb46822afe5ad895e70d553acd8a129b825d1' and r['actual_reader']=='d46cf317ad1c850a5368e23fc817ae177761793c'
  r=load(inner,'audit/INTERNAL_'+opt+'_READ75_V1.json');assert r['one_Newton_actual_water_refusals']==2 and r['one_iteration_actual_N2_heat_refusals']==1 and r['direct_retry_literal_retained_accepted_images']==2 and r['all_accepted_physical_records_literal_to_original_local_cold_proof']
  r=load(inner,'audit/WARM_'+opt+'_READ75_V1.json');assert r['all_original_physical_lines_literal'] and r['physical_lines']==74 and len(r['complete_native_images'])==2 and not r['closed74_owner_executed']
 mf=native.manifest;assert mf['actual_run']==48907555154 and mf['actual_producer']==QUALIFIED_SOURCE and mf['selected_jobs_terminal_success']==4
 assert mf['main_committed_intervals']==48 and mf['main_local_cells']==72 and mf['actual_model_processes']==40 and mf['actual_Reference_attempts']==100
 assert mf['actual_one_Newton_water_refusals']==8 and mf['actual_one_iteration_heat_refusals']==4 and mf['late_missing_donor_refusals']==16
 assert mf['bounded_frozen_profile_native_qualified'] and mf['bounded_own_inner_rollback_native_qualified'] and not mf['whole_SWAP_energy_qualified'] and mf['original71_runtime_failure_unresolved']
 selection=json.loads(git('show','HEAD:tests/nomacro_science75/SELECT_NATIVE75.json'));models=selection['source_sha256'];assert len(models)==31
 assert {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-production-closure/'+p))==sha
 for p in ['tests/nomacro_science75/read_cold75.py','tests/nomacro_science75/audit_native75.py']:assert git('show','HEAD:'+p)==native.read('actual-custody-reader-source/'+p)
 http=load(native,'audit/ORIGINAL_ARTIFACTS75.json');run=load(native,'audit/ORIGINAL_RUN75.json');jobs=load(native,'audit/ORIGINAL_JOBS75.json')
 assert run['head_sha']==QUALIFIED_SOURCE and run['status']=='completed' and run['conclusion']=='success' and len(jobs['jobs'])==len(http['artifacts'])==4
 reports=[];members=0
 for artifact in http['artifacts']:
  aid=artifact['id'];body=native.read('original-http/'+str(aid)+'.zip');assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest']
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():
   b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ75.json'));assert r==load(native,'audit/FRESH_NATIVE75_'+str(aid)+'.json');budgets(r)
  assert r['native_actor'] and r['actual_producer']==r['actual_reader']==QUALIFIED_SOURCE
  assert r['actual_native_internal_refusals']==[dict(n=n,actual_one_Newton_water_refusal=True,actual_one_iteration_heat_refusal=n==2,all_accepted_physical_records_and_native_images_literal_to_same_actor_hot=True) for n in [1,2]]
  reports.append(dict(artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==612
 audit=load(native,'audit/NATIVE_HTTP_AND_CONTROLS75_V1.json');assert audit['selected_jobs_terminal_success']==4 and len(audit['comparisons'])==6
 assert sum(c['complete_images'] for c in audit['comparisons'])==sum(c['exact_images'] for c in audit['comparisons'])==168
 for c in audit['controls']:assert c['omitted_latent_stock_error_J_m2']>1e-5 and c['omitted_active_exterior_liquid_energy_J_m2']>1e-5 and c['opposite_local_energy_and_water_corruptions_cancel_column_but_fail_each_cell']
 return dict(actual_native_producer=QUALIFIED_SOURCE,actual_native_run=mf['actual_run'],selected_terminal_success=4,native_main_intervals=48,native_main_local_cells=72,original_HTTP_members_read=612,full_image_pair_comparisons=168,all_168_selected_image_pairs_exact=True,local_original_failures_preserved=True,old_callbacks_literal_after_only_inspection_metadata_inverse=True,affected_warm_O0_O2_original34_full_measurements_and_native_preserved=True,actual_inner_water_and_heat_refusals_qualified_for_own_state=True,all_original_fixed_limits_unchanged=True,reports=reports,whole_SWAP_energy_qualified=False)
