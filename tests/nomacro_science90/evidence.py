"""Actual immutable admissions and current pure readers; no old owner projection."""
import contextlib,copy,io,json,zipfile
from pathlib import PurePosixPath
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science89.evidence import selected89
from tests.nomacro_science90.current_scope import BASE,QUALIFIED,MODEL
from tests.nomacro_science90 import read_joint90 as physical

def load(a,n):return json.loads(a.read(n))
def pins():return json.loads(git('show','HEAD:integration/nomacro-science90/CURRENT_CUSTODY_V1.json'))

def canonical89():
 p=pins();code,meta=RetainedArchive(p['code89']),RetainedArchive(p['metadata89']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='ef2c26dbc074adfe76ffe53a67cbb947b35b0f73' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='75f1a1' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='43e1c9' and meta.manifest['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT89.bin'),ca[label],ca['actual_tree']);r=load(code,label+'89.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE89_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is ca['whole_crop_energy_qualified'] is ca['persistent_joint_worker_qualified'] is False
 assert ca['original89_unselected_FSI35_lineage_failure']['original_failure_preserved'] and ca['original89_unselected_FSI35_lineage_failure']['model_execution_count']=='NOT_INFERRED'
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected89_evidence=selected89(),old_closed_owners_executed=False,old_owner_HEAD_projected=False)

class ArchivePath:
 """Immutable Path-like view over accepted archive bytes; no disk copies."""
 def __init__(self,a,name=''):self.a=a;self.path=name.rstrip('/')
 @property
 def name(self):return PurePosixPath(self.path).name
 def __truediv__(self,name):return ArchivePath(self.a,self.path+'/'+str(name) if self.path else str(name))
 def read_bytes(self):return self.a.read(self.path)
 def read_text(self):return self.read_bytes().decode()
 def is_symlink(self):return False
 def is_file(self):return self.path in self.a.manifest['files']
 def relative_to(self,other):
  assert not other.path or self.path.startswith(other.path+'/');return PurePosixPath(self.path[len(other.path)+1:] if other.path else self.path)
 def rglob(self,pattern):
  assert pattern=='*';prefix=self.path+'/' if self.path else ''
  return (ArchivePath(self.a,n) for n in self.a.manifest['files'] if n.startswith(prefix))

class OriginalZip:
 def __init__(self,z,members):
  self.z=z;self.manifest={'files':members};assert {i.filename for i in z.infolist() if not i.is_dir()}==set(members)
 def read(self,name):
  b=self.z.read(name);r=self.manifest['files'][name];assert len(b)==r['bytes'] and H(b)==r['sha256'];return b

def normalized_report(r):
 q=copy.deepcopy(r);q.pop('actual_reader')
 # Original first local reader predates the native role/schema extension.
 if 'bounded_local_persistent_joint_worker_qualified' in q:q['bounded_persistent_joint_worker_for_this_profile_qualified']=q.pop('bounded_local_persistent_joint_worker_qualified')
 q.setdefault('native_actor',False);return q

def checked_control(r,reader,native):
 assert r['actual_reader']==reader and r['actual_producer']==(MODEL if native else physical.PRODUCER) and r['count']==len(r['refused'])==len(set(r['refused']))==27
 assert r['positive_reports_kept_in_memory'] and r['full_baseline_report_exact_after_controls'] and r['all_original_source_and_raw_bytes_unchanged'] and r['cancelled_port_forgeries_survived_reader_native_frame_scalar_checks_but_failed_independent_port_physics']
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0 and r['whole_SWAP_energy_qualified'] is r['whole_crop_energy_qualified'] is False

def current_profile(directory,original):
 actor=git('rev-parse','HEAD').decode().strip()
 with contextlib.redirect_stdout(io.StringIO()):r=physical.main(directory,None)
 assert r['actual_reader']==actor and normalized_report(r)==normalized_report(original)
 return dict(actual_model_producer=r['actual_producer'],native_actor=r['native_actor'],optimization=r['optimization'],counts=r['counts'],maxima=r['maxima'],current_pure_reader_executed_at_actual_current_actor=True,raw_native_root_and_leaf_ports_recomputed=True)

def selected90():
 p=pins();local,native=[RetainedArchive(p[k]) for k in ['local90','native90']]
 for a in [local,native]:
  for name in a.manifest['files']:a.read(name)
 lm=local.manifest;assert lm['actual_producer']==physical.PRODUCER and lm['actual_first_passing_independent_reader']=='f38c07573eb791c42e483faefaf8c39e68fe5b31' and lm['actual_current_control_reader']=='b2877c1cd2b167312126706992901cc0d1866dee'
 assert lm['original_hot_vs_cold_diagnostic_reader_binding_assertion_failure_preserved'] and lm['reader_binding_repair_did_not_replay_models'] and lm['counts']['coherent_reader_corruptions_refused']==54
 reports=[]
 for opt in ['O0','O2']:
  original=load(local,'audit/LOCAL_'+opt+'_READ90_V1.json');checked_control(load(local,'audit/LOCAL_'+opt+'_CONTROLS90_V1.json'),lm['actual_current_control_reader'],False);reports.append(current_profile(ArchivePath(local,'local-'+opt),original))
 mf=native.manifest;assert mf['actual_run']==49022714719 and mf['actual_model_producer']==mf['actual_original_independent_reader']==MODEL and mf['actual_fresh_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 expected=dict(actual_compiles=180,actual_links=4,actual_model_processes=24,committed_intervals=40,local_cells=80,actual_new_joint_soil_skin_heat_trial_periods=56,actual_post_soil_leaf_refusals=8,exact_direct_retry_full_joint_images=8,stale_refusals=40,forged_refusals=160,exact_own_hot_chained_cold_full_joint_image_pairs=32,exact_retained87_soil_native_images=80,exact_retained89_leaf_request_result_images=80,coherent_reader_corruptions_refused=108,separate_original_descriptor_identity_and_failure_role_corruptions_refused=12,old_separate_baseline_periods_repeated=0)
 assert mf['counts']==expected and mf['all45_objects_fresh_current_compiler'] and mf['no_compiler_product_ABI_reuse']
 run=load(native,'audit/ORIGINAL_RUN90.json');jobs=load(native,'audit/ORIGINAL_JOBS90.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS90.json')
 assert run['head_sha']==MODEL and run['id']==49022714719 and run['conclusion']=='success' and len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==MODEL and j['run_id']==49022714719 and j['conclusion']=='success' for j in jobs['jobs'])
 packages={};members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;packages[aid]=z
  archive=OriginalZip(z,mf['original_HTTP_members'][str(aid)])
  for n in archive.manifest['files']:archive.read(n);members+=1
  original=json.loads(z.read('PRODUCER_INDEPENDENT_READ90.json'));fresh=load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ90.json');assert original['actual_reader']==MODEL and fresh['actual_reader']==QUALIFIED and normalized_report(original)==normalized_report(fresh)
  reports.append(current_profile(ArchivePath(archive),original));checked_control(json.loads(z.read('PRODUCER_READER_CONTROLS90.json')),MODEL,True);checked_control(load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS90.json'),QUALIFIED,True)
  b=json.loads(z.read('BUILD.json'));assert b['actual_source']==MODEL and b['actual_compiles']==45 and not b['reused_objects'] and b['all45_objects_fresh_current_compiler'] and b['no_compiler_product_ABI_reuse'] and b['compiler_identity_queries']
 assert members==1264
 comparison=load(native,'audit/FOUR_NATIVE_FRESH_READ90_V1.json');assert len(comparison['comparisons'])==comparison['full_binary_image_pair_comparisons']==comparison['exact_binary_image_pair_comparisons']==624
 for pair in comparison['comparisons']:
  a,b=[packages[pair[k]].read(pair['path']) for k in ['left','right']];assert a==b and pair['exact'] and not pair['different_zero_based_word_offsets'] and H(a)==pair['left_sha256']==pair['right_sha256']
 host=load(native,'audit/NATIVE90_PREFRESH_HOST_OBSERVATION_BINDING_V1.json');assert len(host['controls'])==12 and all(v['refused'] for v in host['controls']) and host['model_executions']==0
 assert mf['retainer_locator_refusal_before_mutation_preserved'] and len(mf['fresh_local_report_filename_aliases'])==8
 for canonical,row in mf['fresh_local_report_filename_aliases'].items():assert native.read('fresh-independent-read/'+canonical)==native.read('fresh-independent-read/'+row['actual_original_cache_filename']) and not row['payload_rewritten']
 return dict(actual_native_model_source=MODEL,actual_native_fresh_reader=QUALIFIED,actual_native_run=49022714719,selected_native_jobs_terminal_success=4,original_HTTP_members_read=1264,native_counts=expected,native_full_binary_image_pairs=624,native_exact_binary_image_pairs=624,local_reader_controls_refused=54,native_reader_controls_refused=108,descriptor_identity_and_failure_role_controls_refused=12,original90_hot_cold_diagnostic_reader_refusal_preserved=True,original90_retainer_locator_refusal_preserved=True,publisher_host_match_observation_not_scientific_identity=True,reports=reports,bounded_persistent_joint_soil_skin_stateless_leaf_worker_qualified=True,all_prior_production_SRC_app_reference_bodies_literal=True,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,universal_private_rollback_qualified=False)
