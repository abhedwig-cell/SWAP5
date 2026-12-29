"""Genuine previous admission signatures and actual new whole-state proof."""
import copy,hashlib,io,json,zipfile
from decimal import Decimal as D
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science120.inspect import read_profile
from tests.nomacro_science120.fresh_native import inspect as native

def previous119(pins):
 p=pins['previous_actual119_recovery'];b=git('show',p['data']+':'+p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];f=json.loads(b);assert f['canonical_metadata']=='3bd225563925c95ad80ef0e86e035c858992cb8e' and f['scientific_code_authority']=='67d5ced74953198b852bac69f1e5f3df7d5ba532' and not f['root_goal_complete'];assert pins['previous119_admissions']=={k:f['pins'][k] for k in ['code119','metadata119']}
 code=RetainedArchive(pins['previous119_admissions']['code119']);meta=RetainedArchive(pins['previous119_admissions']['metadata119']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca['M']==ma['P']==f['scientific_code_authority'] and ma['M']==f['canonical_metadata'] and ca['PR']==2108 and ma['PR']==2109 and ca['hard_guard_observed_tool_chunk']=='a7df59' and ma['hard_guard_observed_tool_chunk']=='b7020b'
 assert ca['canonical_admitted'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 def commit(a,n,sha,tree):
  b=a.read(n);assert hashlib.sha1(b'commit '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha and b.splitlines()[0]==('tree '+tree).encode()
 sources=[];metadata=[]
 for actor in ['C','S','M']:
  q=json.loads(code.read(actor+'119.json'));assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree'];assert json.loads(code.read(actor+'_CONTROLS119.json'))['count']==445;commit(code,actor+'_RAW_COMMIT119.bin',ca[actor],ca['actual_tree']);q=copy.deepcopy(q);q.pop('actual_head');q['scope'].pop('actual_head');sources.append(q)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE119_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M'];assert m['current119_positive_controls']==60 and m['current119_refusal_controls']==84 and m['current119_late_refusals_after_actual_soil']==54 and m['prior118_thermal_prefixes']==48 and m['prior117_thermal_prefixes']==768 and m['prior116_actual_thermal_prefixes']==2782;assert not m['sealed_code_or_science_owner_executed'] and m['compiler_executions']==m['model_executions']==0 and not m['whole_SWAP_energy_qualified'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS119_V1.json'))['count']==10;commit(meta,'METADATA_'+actor+'_RAW_COMMIT119.bin',ma[actor],ma['actual_tree']);m.pop('actual_metadata_head');metadata.append(m)
 assert sources[0]==sources[1]==sources[2] and metadata[0]==metadata[1]==metadata[2]
 science=sources[0]['current_selected119'];assert science['positive_controls']==60 and science['refusal_controls']==84 and science['late_refusals_after_actual_soil']==54 and not sources[0]['whole_SWAP_energy_qualified'] and science['previous118']['original_failed_O2_integrity_source_preserved_unqualified']
 return dict(status='ACTUAL119_GENUINE_SOURCE_AND_PURE_METADATA_SIGNATURES_WITH_ALL_PRIOR_UNQUALIFIED_FAILURE_ROLES_PRESERVED',actual_code_M=ca['M'],actual_metadata_M=ma['M'],source_controls_per_actor=445,metadata_controls_per_actor=10,positive_controls=60,refusal_controls=84,late_refusals_after_actual_soil=54,prior118_thermal_prefixes=48,prior117_thermal_prefixes=768,prior116_actual_thermal_prefixes=2782,original116_wrong_summary_count=2778,original_failed_O2_integrity_source_preserved_unqualified=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,all_original_failure_censor_unequal_and_wrong_summary_roles_preserved=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def selected(pins):
 prior=previous119(pins);a=RetainedArchive(pins['local_state120']);n=RetainedArchive(pins['native120']);h=RetainedArchive(pins['local_hash120']);failed=RetainedArchive(pins['original_compile_refusal120']);assert failed.manifest['actual_compiler_processes']==1 and failed.manifest['actual_links']==failed.manifest['actual_model_or_hash_vector_processes']==0 and not failed.manifest['new120_state_qualified']
 for name in failed.manifest['files']:failed.read(name)
 profiles={}
 for opt in ['O0','O2']:
  fresh=read_profile(lambda p:a.read('raw/'+p),opt);assert fresh==a.manifest['independent_read']['profiles'][opt];report=json.loads(a.read('raw/EXECUTION_'+opt+'120.json'));assert report['actual_state_caller_processes']==31 and report['old_physics_compiles']==report['original_periods_reexecuted']==0
  for path,sha in report['source_sha256'].items():assert H(git('show',report['actual_source']+':'+path))==sha and git('show',report['actual_source']+':'+path)==git('show','HEAD:'+path)
  hr=h.manifest['reports'][opt];vectors=json.loads(git('show',hr['actual_source']+':integration/nomacro-science120/INPUTS/HASH_VECTORS120_V1.json'));lines=h.read('products/'+opt+'/actual-hash-vectors.stdout').decode().splitlines();assert len(lines)==37
  for i,(line,row) in enumerate(zip(lines,vectors['vectors']),1):assert line.split()==['HASH120',str(i),str(row['bytes']),row['sha256']]
  assert a.read('products/'+opt+'/caller120.f90')==git('show',report['actual_source']+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',report['actual_source']+':tests/nomacro_science120/state_driver.f90');profiles['local/'+opt]=fresh
 original=n.manifest['independent_native_read'];custody=original['original_custody'];assert custody['actual_source']=='718427d840d2a197bbb6f03c289b04faf4a691b4' and custody['actual_run']==49282996921 and custody['actual_conclusion']=='success'
 for row in custody['original_HTTPs']:
  b=n.read('original-http/'+str(row['artifact'])+'.zip');assert len(b)==row['bytes'] and H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;host='Windows' if 'windows' in row['name'] else 'Ubuntu';fresh=native(z.read,custody['actual_source'],host);assert fresh==original['hosts'][host]
  for opt,profile in fresh['profiles'].items():profiles[host+'/'+opt]=profile
 assert len(profiles)==6;counts={k:sum(p[k] for p in profiles.values()) for k in ['thermal_prefixes','directed_cold_refusals','directed_cold_accepted']};assert counts==dict(thermal_prefixes=72,directed_cold_refusals=144,directed_cold_accepted=24)
 maximum=max(abs(D(step[k])) for p in profiles.values() for route in ['warm','cold'] for step in p[route]['steps'] for k in ['independent_local_full_energy_residual_J_cm2','independent_cumulative_energy_residual_J_cm2']);assert maximum<=D('1e-9')
 return dict(status='CURRENT120_SIX_PROFILE_ACTUAL_WHOLE_THERMAL_STATE_EXACT_COLD_ATOMIC_REFUSAL_AND_COMPLETE_DECLARED_SENSIBLE_PREFIX_ENERGY_BYTES_READ',previous119=prior,profiles=profiles,**counts,digest_vectors=222,warm_control_groups=132,actual_omitted_live_restore_refusals=6,original_new120_compile_only_refusals=1,fixed_energy_gate_J_cm2='1e-9',maximum_absolute_local_or_cumulative_energy_residual_J_cm2=str(maximum),accepted_directed_codec_roles='MANUFACTURED_FORMAT_TYPE_CONTROLS_NOT_AUTHENTIC_TRAJECTORY',joint_original_application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,compiler_executions=0,model_executions=0)
