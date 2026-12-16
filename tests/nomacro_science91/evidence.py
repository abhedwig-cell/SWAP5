"""Actual91 interface receipts and unchanged admitted90 proof; no closed owner replay."""
import copy,io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science90.evidence import ArchivePath,OriginalZip,normalized_report,checked_control
from tests.nomacro_science91.current_scope import BASE,QUALIFIED,expected_custody,energy90_dependencies
from tests.nomacro_science91 import read_gate91
def load(a,n):return json.loads(a.read(n))
def canonical90():
 p=expected_custody();code,meta=[RetainedArchive(p[k]) for k in ['code90','metadata90']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='11f8a1ffa361c4eb127cbdfaf36ffa095b3b2e12' and ma['M']==BASE and ca['PR']==2058 and ma['PR']==2059
 assert ca['hard_guard_observed_tool_chunk']=='0331c7' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='c36124' and meta.manifest['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT90.bin'),ca[label],ca['actual_tree']);r=load(code,label+'90.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE90_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['bounded_persistent_joint_soil_skin_stateless_leaf_worker_qualified'] and ca['native_four_qualified'] and not ca['whole_SWAP_energy_qualified'] and not ca['whole_crop_energy_qualified']
 roles=copy.deepcopy(ca['prior_failure_and_unresolved_roles']);roles['original90_unselected_canonical_contexts']=ca['original90_unselected_canonical_contexts']
 assert roles['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and roles['unresolved_short_fields']==11 and roles['unresolved_long_fields']==9
 assert all(v['conclusion']=='cancelled' and v['actual_model_executions']=='NOT_INFERRED' for v in ca['original90_unselected_canonical_contexts']['unselected_contexts'])
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},actual_original_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,original_source_and_metadata_guards_preserved=True,prior_failure_and_unresolved_roles=roles,old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def unchanged_energy90():
 """Reuse a qualified proof under a new literal dependency contract.

 The closed90 readers have a broader app-tree source gate. They are deliberately
 not invoked on the changed91 app tree; their original gates remain literal.
 The current91 source owner checks all45 actual physical compile inputs and the
 default290 closure, with this sole unrelated checkpoint file outside both.
 """
 p=expected_custody();local,native=[RetainedArchive(p[k]) for k in ['local90','native90']]
 for ar in [local,native]:
  for n in ar.manifest['files']:ar.read(n)
 lm,mf=local.manifest,native.manifest
 assert lm['actual_producer']=='fdd4b916c135ae4be23965beedb599be00c8c1d2' and lm['original_hot_vs_cold_diagnostic_reader_binding_assertion_failure_preserved'] and lm['reader_binding_repair_did_not_replay_models'] and lm['counts']['coherent_reader_corruptions_refused']==54
 originals=[]
 for opt in ['O0','O2']:
  r=load(local,'audit/LOCAL_'+opt+'_READ90_V1.json');assert r['actual_producer']==lm['actual_producer'];checked_control(load(local,'audit/LOCAL_'+opt+'_CONTROLS90_V1.json'),lm['actual_current_control_reader'],False);originals.append(r)
 assert mf['actual_run']==49022714719 and mf['actual_model_producer']==mf['actual_original_independent_reader']=='7bf5624633c597e456931504c06c21eea6d2384f' and mf['actual_fresh_independent_reader']=='40fe1e74c7a86f313ef1b1e1943545ee4f340793' and mf['selected_jobs_terminal_success']==4
 assert mf['full_binary_image_pair_comparisons']==mf['exact_binary_image_pair_comparisons']==624 and mf['counts']['coherent_reader_corruptions_refused']==108 and mf['counts']['separate_original_descriptor_identity_and_failure_role_corruptions_refused']==12
 assert mf['counts']['actual_post_soil_leaf_refusals']==mf['counts']['exact_direct_retry_full_joint_images']==8 and mf['counts']['exact_own_hot_chained_cold_full_joint_image_pairs']==32 and mf['counts']['old_separate_baseline_periods_repeated']==0
 arts=load(native,'audit/ORIGINAL_ARTIFACTS90.json')['artifacts'];members=0
 for a in arts:
  aid=str(a['id']);body=native.read('original-http/'+aid+'.zip');assert len(body)==a['size_in_bytes'] and 'sha256:'+H(body)==a['digest'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  for n,row in mf['original_HTTP_members'][aid].items():b=z.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  original=json.loads(z.read('PRODUCER_INDEPENDENT_READ90.json'));fresh=load(native,'fresh-independent-read/'+aid+'-FRESH_READ90.json');assert original['actual_reader']==mf['actual_model_producer'] and fresh['actual_reader']==mf['actual_fresh_independent_reader'] and normalized_report(original)==normalized_report(fresh)
  checked_control(json.loads(z.read('PRODUCER_READER_CONTROLS90.json')),mf['actual_model_producer'],True);originals.append(original)
 assert members==1264 and len(originals)==6 and len(energy90_dependencies())==45
 return dict(status='UNCHANGED_QUALIFIED90_COMPLETE_ENERGY_AND_ROLLBACK_PROOF_REUSED_BY_LITERAL_ACTUAL_DEPENDENCIES',actual_original_model_sources=[lm['actual_producer'],mf['actual_model_producer']],unchanged_actual_physical_compile_inputs=45,original_native_HTTP_members_read=members,original_native_binary_pair_comparisons=624,original_native_exact_binary_pair_comparisons=624,original_native_post_soil_leaf_refusals=8,original_native_exact_direct_retries=8,original_native_exact_own_cold_pairs=32,original_local_controls_refused=54,original_native_controls_refused=108,original_native_identity_role_controls_refused=12,original90_reader_and_locator_failure_roles_preserved=True,full_energy_limits_unchanged=True,closed90_source_and_science_owners_executed=False,closed90_source_gates_unchanged=True,old_owner_HEAD_projected=False,models_or_original_periods_reexecuted=0,compiler_executions=0,bounded_persistent_joint_soil_skin_stateless_leaf_worker_qualification_preserved=True,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False)
def selected91():
 p=expected_custody();original,local,native=[RetainedArchive(p[k]) for k in ['original91','local91','native91']]
 for ar in [original,local,native]:
  for n in ar.manifest['files']:ar.read(n)
 om,lm,mf=original.manifest,local.manifest,native.manifest
 assert om['original_component_failures']==2 and om['discriminating_control_passes']==6 and om['actual_original_thermal_steps']==8 and not om['production_B1_heat_defect_established'] and not om['B1_patch_selected']
 assert lm['original_failed_prelink_compiles']==6 and lm['actual_links']==4 and lm['actual_neutral_gate_programs']==16 and lm['original_thermal_steps']==0 and lm['original_module_filename_refusal_preserved']
 actor=git('rev-parse','HEAD').decode().strip();profiles=[];payloads={}
 def current(folder,prior,label):
  now=read_gate91.read(folder);assert now.pop('actual_independent_reader')==actor;before=copy.deepcopy(prior);before.pop('actual_independent_reader');assert now==before
  payloads[label]=(folder/'current-N2.bin').read_bytes();assert payloads[label]==(folder/'baseline-N2.bin').read_bytes()
  profiles.append(dict(context=label,actual_producer=now['actual_model_producer'],optimization=now['optimization'],counts=now['counts'],N2_payload_sha256=now['N2_payload_sha256'],full_supported_payload_exact_baseline=True,actual_current_pure_reader_executed=True))
 for opt in ['O0','O2']:current(ArchivePath(local,'local-'+opt),load(local,'reader/'+opt+'.json'),'local-'+opt)
 assert mf['actual_run']==49031202995 and mf['actual_model_producer']==mf['actual_original_independent_reader']==mf['actual_fresh_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 assert mf['counts']==dict(actual_compiles=24,actual_links=8,actual_neutral_gate_programs=32,baseline_successful_gate_calls=16,current_N1_early_refusals=8,current_N2_successful_gate_calls=8,original_thermal_steps=0,original_water_crop_steps=0,original_project_periods=0)
 run=load(native,'audit/ORIGINAL_RUN91.json');jobs=load(native,'audit/ORIGINAL_JOBS91.json')['jobs'];assert run['id']==49031202995 and run['head_sha']==QUALIFIED and run['conclusion']=='success' and len(jobs)==4 and all(j['run_id']==49031202995 and j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs)
 members=0
 for aid,row in mf['original_artifacts'].items():
  a=row['original_artifact'];body=native.read('original-http/'+aid+'.zip');assert len(body)==a['size_in_bytes'] and 'sha256:'+H(body)==a['digest'] and a['workflow_run']['head_sha']==QUALIFIED and a['workflow_run']['id']==49031202995
  z=zipfile.ZipFile(io.BytesIO(body));archive=OriginalZip(z,row['original_HTTP_members'])
  for n in archive.manifest['files']:archive.read(n);members+=1
  before=json.loads(z.read('PRODUCER_INDEPENDENT_GATE_READ91.json'));assert before==load(native,'fresh-independent-read/'+aid+'-FRESH_GATE_READ91.json')
  current(ArchivePath(archive),before,row['context'])
 assert members==264 and len(profiles)==6 and len(mf['comparisons'])==15
 for pair in mf['comparisons']:assert payloads[pair['left']]==payloads[pair['right']] and len(payloads[pair['left']])==pair['bytes']==88 and H(payloads[pair['left']])==pair['sha256'] and pair['exact']
 assert mf['within_profile_exact_supported_N2_pairs']==6 and mf['total_supported_N2_image_pair_checks']==21
 return dict(actual_native_model_source=QUALIFIED,actual_native_run=49031202995,native_selected_jobs_terminal_success=4,original_HTTP_members_read=members,native_counts=mf['counts'],within_profile_exact_supported_N2_pairs=6,cross_profile_exact_supported_N2_pairs=15,total_supported_N2_image_pair_checks=21,profiles=profiles,original_local_mod_filename_prelink_refusal_preserved=True,original_unsupported_N1_component_failures_preserved=2,original_N2_and_zero_component_controls_preserved=6,B1_patch_selected=False,production_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False)
