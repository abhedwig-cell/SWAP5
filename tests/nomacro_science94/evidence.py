"""Read actual retained scientific bytes; never execute or project closed owners."""
import copy,io,itertools,json,struct,zipfile
from fractions import Fraction as F
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science92.evidence import selected92,unchanged_energy90
from tests.nomacro_science94.read_e08_comparison94 import audit as closed_E08
from tests.nomacro_science94.current_scope import BASE,QUALIFIED,expected_custody
def load(ar,name):return json.loads(ar.read(name))
def canonical92():
 p=expected_custody();code,meta,ops=[RetainedArchive(p[k]) for k in ['code92','metadata92','operations92']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2062 and ca['M']==ma['P']=='a2dc2f7673a2f58f659aba909bc7046597f74073' and ma['PR']==2063 and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='83b710' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='bdcca6'
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT92.bin'),ca[label],ca['actual_tree']);r=load(code,label+'92.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE92_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_C_pull_request_LATEST_CONTROL.json','METADATA_C_push_LATEST_CONTROL.json','METADATA_M_push_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:
  cut=load(ops,name);assert cut['all_observed_terminal'] and all(row['status_before']=='completed' for row in cut['runs'])
 assert len(load(ops,'CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json')['runs'])==len(load(ops,'METADATA_M_pull_request_LATEST_CONTROL.json')['runs'])==143
 assert all(v['conclusion_before']=='cancelled' for v in load(ops,'METADATA_M_push_LATEST_CONTROL.json')['runs'])
 prlog=load(code,'PR_UNSELECTED_FAILED_JOB_150862767665_ORIGINAL_DECODED_LOG92_V1.json')['content'];mlog=load(code,'M_UNSELECTED_FAILED_JOB_150866376589_ORIGINAL_DECODED_LOG92_V1.json')['content'];assert 'selection candidate dependency drift' in prlog and 'nomacro_science68/fsi35_preservation.py' in mlog and 'line 47' in mlog and 'AssertionError' in mlog
 roles=copy.deepcopy(ca['prior_failure_and_unresolved_roles']);roles['original92_unselected_contexts']=load(code,'UNSELECTED_M_CONTEXT_ROLES92_V1.json');roles['original92_PR_FCI107_selection_drift_failure']=dict(run=49045791773,job=150862767665,original_failure_preserved=True,actual_model_executions='NOT_INFERRED');roles['original92_code_M_FSI35_source_pin_failure']=dict(run=49046894124,job=150866376589,original_failure_preserved=True,actual_model_executions='NOT_INFERRED')
 # The accepted historical92 retainer inherited a legacy field name. Keep its
 # bytes and explicitly bind its actual92 rows; never relabel them as91 facts.
 assert ca['original91_unselected_canonical_contexts']==roles['original92_unselected_contexts']
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,original_failure_and_unresolved_roles=roles,legacy92_manifest_field_name_preserved='original91_unselected_canonical_contexts',legacy_field_actual92_contexts_bound_from_original_named_file=True,closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False)
def diagnostic93():
 ar=RetainedArchive(expected_custody()['diagnostic93'])
 for name in ar.manifest['files']:ar.read(name)
 lemma=load(ar,'BOUNDED_FMA_INVERSION_LEMMA93_V1.json');single=load(ar,'TOP_RESIDUAL_SINGLE_FMA_DISCRIMINATOR93_V1.json');dis=load(ar,'ORIGINAL_OBJECT_DISASSEMBLY93_V1.json')
 assert lemma['controls_refused']==50 and lemma['all_ten_optimized_inverse_accumulators_unique'] and not lemma['direct_original_private_accumulator_observed'] and lemma['overall92_source_level_cause']=='NOT_ESTABLISHED'
 assert not single['all_ten_single_FMA_optimized_originals_exact'] and lemma['original_single_FMA_negative_preserved'] and not lemma['all1374_image_differences_explained']
 original=RetainedArchive(ar.manifest['source92_custody']['native92']);zips={};objects=0
 for name,row in ar.manifest['retained_original_object_locators'].items():
  aid=row['original_artifact_id']
  if aid not in zips:
   raw=original.read(row['original_HTTP_logical_name']);assert 'sha256:'+H(raw)==original.manifest['original_artifacts'][str(aid)]['original_artifact']['digest'];zips[aid]=zipfile.ZipFile(io.BytesIO(raw));assert zips[aid].testzip() is None
  b=zips[aid].read(row['original_HTTP_member']);assert len(b)==row['bytes'] and H(b)==row['sha256'];objects+=1
 assert objects==32 and len(dis['objects'])==32 and len(lemma['profiles'])==10
 return dict(bounded_first_step_residual_reconstructions=10,arithmetic_controls_refused=50,original_compiler_objects_read=32,original_single_FMA_negative_preserved=True,two_FMA_exact_under_literal_ponded_head_branch_and_unique_inverse_accumulators=True,direct_original_private_accumulator_observed=False,all_prior92_difference_source_level_cause='NOT_ESTABLISHED',all1374_serialized_differences_explained=False,model_or_compiler_executions=0,whole_SWAP_energy_qualified=False)
def original_case(raw,reference):
 assert len(raw)==224;n,case=struct.unpack_from('<qq',raw);assert n==2 and reference['case']==case;v=list(map(F,struct.unpack_from('<26d',raw,16)));dt=v[0];dz=v[1:3];dist=v[3:6];th0=v[6:8];th1=v[8:10];t0=v[10:12];t1=v[12:14];cap=v[14:16];conductivity=v[16:18];fq,fc,fo=v[18:21];sat=v[21:23];top,bottom,qt=v[23:26]
 assert dt==F(1,4) and dz==[F(10)]*2 and dist==[F(5),F(10),F(5)] and th0==[F(1,4),F(3,8)] and sat==[F(1,2)]*2 and sum(th0)==sum(th1) and qt==0 and top==t1[0] and bottom==t0[1]
 assert th1==(th0 if case==0 else [F(5,16)]*2) and t0==([F(10)]*2 if case==1 else ([F(20),F(5)] if case==3 else [F(5),F(20)]))
 interior=dt*conductivity[1]/dist[1]*(t1[0]-t1[1]);local=[dz[0]*cap[0]*(t1[0]-t0[0])+interior,dz[1]*cap[1]*(t1[1]-t0[1])-interior];assert max(map(abs,local))<=F(1,10**9)
 solid=(fq*2660*800+fc*2650*900+fo*1300*1920)/10**6;cw=F(418,100);cg=F(1212,10**6);c0=[solid+cw*th0[j]+cg*(sat[j]-th0[j]) for j in range(2)];c1=[solid+cw*th1[j]+cg*(sat[j]-th1[j]) for j in range(2)];du=[dz[j]*(c1[j]*t1[j]-c0[j]*t0[j]) for j in range(2)];column=sum(du)
 assert str(column)==reference['exact_full_sensible_inventory_column_change_J_cm2'] and float(column)==reference['full_sensible_inventory_column_change_J_cm2'] and list(map(float,local))==reference['original_midpoint_conductive_cell_residual_J_cm2']
 passed=abs(column)<=F(1,10**9);assert passed==reference['closed_complete_sensible_inventory_pass']==(case in [0,1]);return column
def selected94():
 p=expected_custody();local,native=[RetainedArchive(p[k]) for k in ['local94','native94']]
 for ar in [local,native]:
  for name in ar.manifest['files']:ar.read(name)
 lm,nm=local.manifest,native.manifest;assert lm['counts']==dict(actual_compiles=26,actual_links=4,actual_component_processes=4,actual_original_thermal_steps=8,actual_E08_trials=8,reader_controls_refused=16,original_component_inventory_failures=4,original_component_inventory_control_passes=4,original_conduction_equation_passes=8)
 assert nm['actual_original_model_source']=='9469707db73140863f1915f997ab0e22df5c1879' and nm['actual_original_run']==49051369448 and nm['actual_readonly_source']==QUALIFIED and nm['actual_readonly_run']==49052641189
 assert nm['original_native_jobs_terminal_failure']==nm['original_wrapper_return_contract_failures_preserved']==4 and nm['original_native_jobs_terminal_success']==0 and nm['readonly_jobs_terminal_success']==4 and nm['bounded_four_native_comparison_qualified'] and nm['original_controls_steps_skipped']==4
 assert nm['counts']==dict(actual_native_compiles=52,actual_native_links=8,actual_native_component_processes=8,actual_original_thermal_steps=16,actual_E08_trials=16,original_conduction_equation_cases_pass=16,original_closed_inventory_control_cases_pass=8,original_closed_inventory_cases_failure_preserved=8,E08_complete_sensible_cases_pass=16,host_readonly_coherent_controls_refused=32,independent_local_fresh_controls_refused=32,correction_compiler_executions=0,correction_link_executions=0,correction_model_executions=0)
 jobs=load(native,'audit/ORIGINAL_JOBS94.json')['jobs'];rjobs=load(native,'audit/READONLY_ORIGINAL_JOBS94.json')['jobs'];assert len(jobs)==len(rjobs)==4 and all(j['run_id']==49051369448 and j['head_sha']==nm['actual_original_model_source'] and j['conclusion']=='failure' for j in jobs) and all(j['run_id']==49052641189 and j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in rjobs)
 for j in jobs:assert "TypeError: 'NoneType' object is not subscriptable" in load(native,'audit/ORIGINAL_NATIVE94_'+str(j['id'])+'_FAILED_JOB_LOG_V1.json')['content']
 original_custody=load(native,'audit/ORIGINAL_HTTP_CUSTODY94_V1.json');ro_custody=load(native,'audit/READONLY_HTTP_CUSTODY94_V1.json');images={};member_counts={'model':0,'readonly':0};reference_original=load(local,'audit/LOCAL_O0_ORIGINAL_CLOSED_READ94_V1.json');reference_modern=load(local,'audit/LOCAL_O0_E08_CLOSED_READ94_V1.json')
 for opt in ['O0','O2']:
  context='local-'+opt;images[context]={}
  for group in ['original','e08']:
   for case in range(4):images[context][group+'-case'+str(case)]=local.read(group+'-'+opt+'/results/case'+str(case)+'.bin')
  ctrl=load(local,'audit/LOCAL_'+opt+'_E08_CLOSED_CONTROLS94_V1.json');assert ctrl['count']==8 and ctrl['all_original_input_and_result_bytes_unchanged']
 for aid,row in original_custody['original_artifacts'].items():
  raw=native.read('retained-original/original-http/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,m in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==m['bytes'] and H(b)==m['sha256'];member_counts['model']+=1
  b=json.loads(z.read('model/BUILD.json'));context=b['input_context'];assert context not in images and b['actual_source']==nm['actual_original_model_source'] and b['all13_compiler_objects_fresh_current_host'] and not b['historical_compiler_product_ABI_reuse'] and not b['reused_objects'] and b['actual_compiles']==13 and b['actual_links']==b['actual_model_processes']==2 and len(b['events'])==17 and all(e['returncode']==0 for e in b['events'])
  images[context]={group+'-case'+str(case):z.read('model/'+group+'/results/case'+str(case)+'.bin') for group in ['original','e08'] for case in range(4)}
  assert json.loads(z.read('PRODUCER_ORIGINAL_READ94.json'))['rows']==reference_original['rows'] and json.loads(z.read('PRODUCER_E08_READ94.json'))['rows']==reference_modern['rows'] and 'PRODUCER_COMPARISON_READ94.json' not in row['original_HTTP_members']
 for aid,row in ro_custody['original_artifacts'].items():
  raw=native.read('readonly-http/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;context=row['actual_model_context']
  for name,m in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==m['bytes'] and H(b)==m['sha256'];member_counts['readonly']+=1
  r=json.loads(z.read('FRESH_COMPARISON_READ94.json'));assert r['actual_independent_reader']==QUALIFIED and r['actual_original_model_source']==nm['actual_original_model_source'] and r['input_context']==context and r['compiler_executions']==r['link_executions']==r['model_executions']==r['old_native_publisher_executions']==0 and not r['old_owner_HEAD_projected']
  for name in ['FRESH_ORIGINAL_READ94.json','FRESH_E08_READ94.json','FRESH_CONTROLS94.json']:
   remote=json.loads(z.read(name));fresh=load(native,'independent-local-fresh/'+context+'/'+name)
   if name=='FRESH_CONTROLS94.json':assert remote==fresh and remote['count']==8 and remote['all_original_input_and_result_bytes_unchanged']
   else:
    assert remote['actual_independent_reader']==fresh['actual_independent_reader']==QUALIFIED
    a,b=dict(remote),dict(fresh)
    for key in ['actual_independent_reader','reader_sha256']:a.pop(key);b.pop(key)
    assert a==b
  assert all(v['all_normative_fields_exact'] and v['only_actual_reader_identity_fields_excepted']==['actual_independent_reader','reader_sha256'] for v in r['source_and_producer_reports'])
 assert member_counts=={'model':380,'readonly':24} and len(images)==6 and all(len(v)==8 for v in images.values())
 pairs=exact=0
 for left,right in itertools.combinations(sorted(images),2):
  for name,b in images[left].items():pairs+=1;assert b==images[right][name];exact+=1
 assert pairs==exact==120;columns=[];maximum=F(0)
 for case in range(4):
  original=images['local-O0']['original-case'+str(case)];modern=images['local-O0']['e08-case'+str(case)];columns.append(float(original_case(original,reference_original['rows'][case])));row=closed_E08(original,modern,case);assert row==reference_modern['rows'][case];maximum=max(maximum,abs(F(row['exact_closed_column_inventory_change_J_cm2'])))
 assert float(maximum)==lm['maximum_E08_independent_column_residual_J_cm2'] and columns==lm['original_component_inventory_residuals_J_cm2']
 return dict(actual_original_model_source=nm['actual_original_model_source'],actual_original_run=nm['actual_original_run'],actual_readonly_source=QUALIFIED,actual_readonly_run=nm['actual_readonly_run'],original_native_jobs_terminal_failure=4,original_native_jobs_terminal_success=0,original_controls_steps_skipped=4,readonly_jobs_terminal_success=4,local_counts=lm['counts'],native_counts=nm['counts'],original_HTTP_members_read=member_counts['model'],readonly_HTTP_members_read=member_counts['readonly'],six_context_raw_case_pairs=pairs,six_context_exact_raw_case_pairs=exact,six_context_unequal_raw_case_pairs=0,total_original_closed_inventory_failure_cases=12,original_component_inventory_residuals_J_cm2=columns,maximum_conservative_independent_column_residual_J_cm2=float(maximum),original_four_native_None_return_failures_preserved=True,all_normative_original_and_fresh_report_fields_exact=True,all_original_and_fresh_report_bodies_preserved=True,old_failed_publisher_or_closed_source_owner_executed_at_new_HEAD=False,old_owner_HEAD_projected=False,original_physical_model_or_periods_reexecuted=0,compiler_executions=0,model_executions=0,full_original_project_admissibility_established=False,production_default_B1_heat_defect_established=False,B1_patch_selected=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
