"""Seal actual complete signed active RIA admission; do not rebind prior evidence."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,zipfile
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
C='97e889e888f84b895c00fff4ab8098ee9298fb0d';B='49ce65ebbba6791eb1a9790295ea7ae28d507e4a';T='a6add9d654ac921b9269e6a3691fae45eed0693f';S='4cb09207a493069e5b3b78b7375f05a1aa48b2dc';N='6797b9fd6764b4911e415efe9fda4f0aa22a2418'
p=argparse.ArgumentParser();p.add_argument('--merge',required=True);a=p.parse_args();M=a.merge;assert re.fullmatch('[0-9a-f]{40}',M)
git=lambda *v:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*v],cwd=R)
sha=lambda b:hashlib.sha256(b).hexdigest();load=lambda n:json.loads((E/n).read_bytes())
observer=git('rev-parse','HEAD').decode().strip();assert observer==M and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
for head in [M,C,S]:assert git('rev-parse',head+'^{tree}').decode().strip()==T
assert git('show','-s','--format=%P',M).decode().split()==[B,C]
observations={}
for version,head in [('CANDIDATE2',C),('ACTUAL_MERGE1',M)]:
 for mode in ['PUBLIC','PUBLICATION']:
  stem='HYDRAULIC24_'+version+'_'+mode+'_V1';q=load(stem+'.json')
  assert q['returncode']==0 and q['error'] is None and q['before']==q['after']
  assert q['before']['head']==head and q['before']['tree']==T and q['before']['status']==''
  assert q['before']['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(q['before']['original_project_files'])==56
  assert q['compiler_executions']==q['model_executions']==0 and not (E/(stem+'.stderr.txt')).read_bytes()
  raw=(E/(stem+'.stdout.txt')).read_bytes()
  if mode=='PUBLIC':
   v=json.loads(raw[raw.index(b'{'):]);assert v['physically_executed_current_contexts']==216 and v['affected_existing_requalified_contexts']==120 and v['actually_new_contexts']==96 and v['physically_executed_primary_days']==7560 and v['physically_executed_exact_cold_windows']==648 and v['coadmitted_contexts']==1740 and v['new_scope_primary_days']==3360 and v['new_scope_exact_cold_windows']==288
  else:
   assert q['ordinary_python_default_dont_write_bytecode'] is False and q['child_bytecode_environment_variables_absent'] is True and b'PUBLICATION_REPLAY_SELECTED=false' in raw
  observations[stem]=dict(actual_head=head,seconds=q['seconds'],streams={ext:dict(bytes=len((E/(stem+'.'+ext)).read_bytes()),sha256=sha((E/(stem+'.'+ext)).read_bytes())) for ext in ['stdout.txt','stderr.txt']})
selection=load('HYDRAULIC24_EXPECTED_WORKFLOWS_V1.json')
assert selection['actual_candidate']==C and selection['actual_parent']==B and selection['actual_tree']==T
pr=load('HYDRAULIC24_PR1822_COMPLETE_ORIGINAL_LOG_CUSTODY_V1.json');canonical=load('HYDRAULIC24_ACTUAL_MERGE_ORIGINAL_LOG_CUSTODY_V1.json')
for q,key in [(pr,'expected_pull_request_workflows'),(canonical,'expected_canonical_push_workflows')]:
 assert q['active_runs']==[] and len(q['runs'])==len(selection[key]) and all(v['conclusion']=='success' for v in q['runs'])
 for item in q['jobs']:
  raw=(E/item['original_log']).read_bytes();assert len(raw)==item['bytes'] and sha(raw)==item['sha256'] and item['conclusion']=='success'
checks=load('HYDRAULIC24_PR1822_PREMERGE_CHECKS_ORIGINAL_API_V1.json')
assert checks['total_count']==len(checks['check_runs']) and all(v['head_sha']==C and v['status']=='completed' and v['conclusion'] in ['success','skipped'] for v in checks['check_runs'])
neg=load('HYDRAULIC24_FINAL1_NEGATIVES_V1.json');assert neg['candidate']==N and len(neg['controls'])==4 and all(v['actual_refusal'] and v['actual_one_file_delta'] for v in neg['controls'])
assert next(v for v in neg['controls'] if v['role']=='PUBLICATION')['actual_publication_replay_selected'] is True
owner='tests/nomacro_drainage/ria12_active_mean_limits_verify.py'
def normalized(head):
 raw=git('show',head+':'+owner);assert len(re.findall(rb"^SEALED='[0-9a-f]{40}'$",raw,re.M))==1
 return re.sub(rb"^SEALED='[0-9a-f]{40}'$",b"SEALED='<actual-source-anchor>'",raw,flags=re.M)
assert normalized(N)==normalized(C)
delta=git('diff','--name-only',N,C).decode().splitlines();assert all(v.startswith('integration/f-ci/nomacro-complete01/') or v==owner for v in delta)
custody=load('HYDRAULIC24_CURRENT_NEGATIVE_CUSTODY_RAW_V1.json');assert custody['actual_candidate']==N and custody['sha256']=='ec14d230a89e40193e99179dff8d98c9f78cdb6e599270636412660263990af6' and sha((E/custody['archive']).read_bytes())==custody['sha256']
files={}
for f in sorted(E.iterdir()):
 if not f.is_file():continue
 if f.name.startswith('HYDRAULIC24_') and 'ADMISSION_RAW' not in f.name and 'MERGE_RECEIPT' not in f.name:
  if re.search(r'\.zip\.part[0-9]+$',f.name):continue
  if f.suffix=='.zip' and 'ACTUAL_NEGATIVE_GENUINE_GIT_OBJECTS' not in f.name:continue
  files['observations/'+f.name]=f
 elif f.name.startswith('hydraulic24-') and f.suffix=='.py':files['external-controllers/'+f.name]=f
out=E/'HYDRAULIC24_ADMISSION_RAW_V1.zip'
sealed=load('HYDRAULIC24_ADMISSION_RAW_V1.json');members=sealed['members']
assert sha(out.read_bytes())==sealed['sha256'] and out.stat().st_size==sealed['bytes']
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and set(z.namelist())==set(members)
 for name,q in members.items():
  raw=z.read(name);assert len(raw)==q['bytes'] and sha(raw)==q['sha256']
raw=out.read_bytes();descriptor=dict(status='ACTUAL_ACTIVE_RIA_EXACT_ZERO_MEAN_LIMITS_ADMISSION_ORIGINAL_BYTES_SEALED',archive=out.name,bytes=len(raw),sha256=sha(raw),parts=[dict(file=out.name,bytes=len(raw),sha256=sha(raw))],members=members,actual_packaging_observer=observer,actual_qualified_canonical_postimage=M,source_or_HEAD_projected=False,original_bytes_normalized=False,failed_attempts_relabelled=False,scientific_archives_duplicated=False,compiler_executions=0,model_executions=0)
assert descriptor==sealed,'Never overwrite the original already sealed manifest'
status=json.loads(git('show',C+':integration/f-ci/nomacro-complete01/STATUS.json'));co=status['coadmission']
assert co['contexts']==1740 and co['short35_contexts']==1630 and co['exact_cold_windows']==5160 and co['native_calendar_samples']==7122 and co['previous_canonical']==json.loads(git('show',B+':integration/f-ci/nomacro-complete01/STATUS.json'))['coadmission']['previous_canonical']
receipt=dict(status='ACTUAL_CANONICAL1740_BOUNDED_ORIGINAL_ACTIVE_RIA_EXACT_ZERO_MEAN_LIMITS_ADMISSION_VERIFIED',PR=1822,actual_packaging_observer=observer,actual_merge=M,previous_canonical=B,ordered_parents=[B,C],qualified_candidate=C,synthetic_merge=S,whole_tree=T,actual_public_observations=observations,successful_PR_workflows=len(pr['runs']),successful_PR_checks=sum(v['conclusion']=='success' for v in checks['check_runs']),skipped_PR_checks=sum(v['conclusion']=='skipped' for v in checks['check_runs']),canonical_push_workflows_success=len(canonical['runs']),original_terminal_PR_logs=len(pr['jobs']),original_terminal_canonical_logs=len(canonical['jobs']),actual_committed_pushed_negatives=4,actual_negative_baseline=N,actual_negative_guard_whole_body_equal_except_literal_source_anchor=True,final_candidate_positive_reexecuted=True,coadmission=co,physically_executed_current_contexts=216,affected_existing_requalified_contexts=120,actually_new_contexts=96,physically_executed_primary_days=7560,physically_executed_exact_cold_windows=648,new_scope_primary_days=3360,new_scope_exact_cold_windows=288,new_scope_native_own_positives=96,new_scope_compiled_native_refusals=2832,new_scope_public_transactions=96,unchanged_original_mean2_contexts_inherited_without_model_replay=120,scope='Thirty affected original mean6 cases and24 new representative mean1/3/4/5 cases per Windows/Ubuntu O0/O2; original35 dates, original NoHeat and numerical heat/Snow water/CDE processes and active RIA flags; exact cold/native/transaction checks.',reference_correction='NOMACRO-RIA12-EXACT-ZERO-MEAN-LIMITS-01',positive_original_component_rows_per_platform_optimization=48,original_controlled_zero_operator_refusals_per_platform_optimization=5,corrected_finite_zero_mean_and_composite_head_derivatives_per_platform_optimization=5,undefined_nonzero_bare_geometric_tangent_still_refused=True,positive_K_expressions_and_multiplication_order_unchanged=True,actual_K_or_pressure_state_or_inputs_normalized=False,family_specific_water_CDE_limits_unchanged=True,thermal_global_water_limit_not_invented=True,all_legacy_diagnostic_failure_and_PASS_roles_preserved=True,automatic_fallback=False,old_BUILD_or_scientific_identities_rebound=False,canonical_admission=True,functional_completeness='PARTIAL',scientific_equivalence='NOT_QUALIFIED',global_family_counts='UNKNOWN',global_gap_counts='UNKNOWN',fixed_RC3_changed=False,macro_work_touched=False,admission_archive=dict(file=out.name,bytes=len(raw),sha256=sha(raw)),next_functional_batch='Reconcile original analytical temperature and temperature-dependent RIA composition against actual reader/dispatch/native/cache dependencies. Missing original coefficient/mean7/tillage inputs remain explicit data gaps; do not fabricate historical fixtures.')
receipt['candidate_coadmission_previous_canonical_is_inherited_historical_metadata']=True
receipt['historical_previous_canonical_field']=co['previous_canonical']
receipt['actual_previous_canonical_verified_from_original_API_and_ordered_merge_parents']=B
receipt['first_seal_attempt_metadata_assertion_failed_after_archive_validation_no_model_failure']=True
receipt['sealed_archive_reused_without_byte_or_manifest_changes']=True
(E/'HYDRAULIC24_MERGE_RECEIPT_V1.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
assert git('rev-parse','HEAD').decode().strip()==observer and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
print(descriptor['status'],len(raw),sha(raw),len(members),flush=True)
