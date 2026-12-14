"""Actual previous admission signatures and current coupled original byte proof."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.inspect import same
from tests.nomacro_science119.inspect import observe
from tests.nomacro_science119.fresh_native import inspect as native
def previous118(pins):
 p=pins['previous_actual118_recovery'];b=git('show',p['data']+':'+p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];f=json.loads(b)
 assert f['canonical_metadata']=='310a20daad21850ebd3a184bd844de2049a0c45c' and f['scientific_code_authority']=='dbbfe8b696502173d14b0ee0f746b1da3172c6b9' and not f['root_goal_complete']
 assert same(pins['previous118_admissions'],{k:f['pins'][k] for k in ['code118','metadata118']})
 code=RetainedArchive(pins['previous118_admissions']['code118']);meta=RetainedArchive(pins['previous118_admissions']['metadata118']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']==f['scientific_code_authority'] and ma['M']==f['canonical_metadata'] and ca['PR']==2106 and ma['PR']==2107 and ca['hard_guard_observed_tool_chunk']=='30e600' and ma['hard_guard_observed_tool_chunk']=='e1adf5'
 assert ca['canonical_admitted'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 def commit(a,n,sha,tree):
  b=a.read(n);assert hashlib.sha1(b'commit '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha and b.splitlines()[0]==('tree '+tree).encode()
 source=[];metadata=[]
 for actor in ['C','S','M']:
  q=json.loads(code.read(actor+'118.json'));assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree'];assert json.loads(code.read(actor+'_CONTROLS118.json'))['count']==433;commit(code,actor+'_RAW_COMMIT118.bin',ca[actor],ca['actual_tree']);q=copy.deepcopy(q);q.pop('actual_head');q['scope'].pop('actual_head');source.append(q)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE118_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M'];assert m['current118_thermal_prefixes']==48 and m['prior117_thermal_prefixes']==768 and m['prior116_actual_thermal_prefixes']==2782 and m['original_failed_O2_integrity_source_preserved_unqualified'];assert not m['sealed_code_or_science_owner_executed'] and m['compiler_executions']==m['model_executions']==0 and not m['whole_SWAP_energy_qualified'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS118_V1.json'))['count']==10;commit(meta,'METADATA_'+actor+'_RAW_COMMIT118.bin',ma[actor],ma['actual_tree']);m.pop('actual_metadata_head');metadata.append(m)
 assert source[0]==source[1]==source[2] and metadata[0]==metadata[1]==metadata[2]
 q=source[0];science=q['current_selected118'];assert science['positive_trials']==90 and science['refused_trials']==66 and science['thermal_prefixes']==48 and science['original_failed_O2_state_crc']=='0000000000000000' and science['original_failed_source_preserved_unqualified'] and not q['whole_SWAP_energy_qualified']
 return dict(status='ACTUAL118_GENUINE_SOURCE_AND_PURE_METADATA_SIGNATURES_WITH_UNQUALIFIED_ORIGINAL_CRC_FAILURE_PRESERVED',actual_code_M=ca['M'],actual_metadata_M=ma['M'],source_controls_per_actor=433,metadata_controls_per_actor=10,positive_trials=90,refused_trials=66,thermal_prefixes=48,prior117_thermal_prefixes=768,prior116_actual_thermal_prefixes=2782,original116_wrong_summary_count=2778,original_failed_O2_integrity_source_preserved_unqualified=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,all_original_failure_censor_unequal_and_wrong_summary_roles_preserved=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
def selected(pins):
 prior=previous118(pins);a=RetainedArchive(pins['local119']);n=RetainedArchive(pins['native119']);profiles={};local=a.manifest
 for opt in ['O0','O2']:
  root='products/'+opt+'/';r=json.loads(a.read(root+'EXECUTION119.json'));fresh=observe(a.read(root+'coupled119.stdout'));assert same(fresh,r['observations']) and same(fresh,local['reports'][opt]['observations']);assert r['positive_controls']==10 and r['refusal_controls']==14 and r['late_refusals_after_actual_soil']==9
  for p,sha in r['sources'].items():assert H(git('show',r['actual_source']+':'+p))==sha and git('show',r['actual_source']+':'+p)==git('show','HEAD:'+p)
  profiles['local/'+opt]=dict(observations=fresh,positive_controls=10,refusal_controls=14,late_refusals_after_actual_soil=9,actual_exact_input_and_state_controls=24,actual_full_direct_retries=24)
 original=n.manifest['independent_native_read'];custody=original['original_custody'];assert custody['actual_source']=='7045800e0e1974379bab26e24a7cc1ea88039375' and custody['actual_run']==49266054386 and custody['actual_conclusion']=='success'
 for row in custody['original_HTTPs']:
  b=n.read('original-http/'+str(row['artifact'])+'.zip');assert len(b)==row['bytes'] and H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;host='Windows' if 'windows' in row['name'] else 'Ubuntu';fresh=native(z.read,custody['actual_source'],host);assert same(fresh,original['hosts'][host])
  for opt,profile in fresh['profiles'].items():profiles[host+'/'+opt]=profile
 assert len(profiles)==6;counts={k:sum(p[k] for p in profiles.values()) for k in ['positive_controls','refusal_controls','late_refusals_after_actual_soil','actual_exact_input_and_state_controls','actual_full_direct_retries']}
 assert counts==dict(positive_controls=60,refusal_controls=84,late_refusals_after_actual_soil=54,actual_exact_input_and_state_controls=144,actual_full_direct_retries=144)
 return dict(status='CURRENT119_SIX_PROFILE_ACTUAL_COUPLED_CELL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_WITH_ATOMIC_LATE_REFUSAL_BYTES_READ',previous118=prior,profiles=profiles,**counts,fixed_energy_gate_J_cm2='1e-9',maximum_absolute_local_or_full_residual_J_cm2=original['maximum_absolute_local_or_full_residual_J_cm2'],actual_driver_calls=dict(per_profile_coupled_trials=49,total_coupled_trials=294,accepted_including_initial_and_retries=210,refused=84),joint_native_publication_qualified=False,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,compiler_executions=0,model_executions=0)
