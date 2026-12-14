"""Read genuine old admission signatures and actual new121 proof bytes."""
import copy,hashlib,io,json,zipfile
from decimal import Decimal as D
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science121.forward_gate import inspect as clock_read
from tests.nomacro_science121.inspect_state import read_profile
from tests.nomacro_science121.inspect_internal import inspect as internal_read
from tests.nomacro_science121.fresh_native import inspect as native_read,ImagePath

def same(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)

def previous120(pins):
 p=pins['previous_actual120_recovery'];body=git('show',p['data']+':'+p['path']);assert len(body)==p['bytes'] and H(body)==p['sha256'];f=json.loads(body)
 assert f['canonical_metadata']=='7b1e7a91eb5403dc27e51e2e2b5a45f5421e9870' and f['scientific_code_authority']=='6444c0b8b384a1c456f4114c509284f28c6ed2a8' and not f['root_goal_complete']
 code=RetainedArchive(f['pins']['code120']);meta=RetainedArchive(f['pins']['metadata120']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']==f['scientific_code_authority'] and ma['M']==f['canonical_metadata'] and ca['PR']==2110 and ma['PR']==2111 and ca['hard_guard_observed_tool_chunk']=='f87c1a' and ma['hard_guard_observed_tool_chunk']=='8e77df'
 assert ca['canonical_admitted'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 def commit(a,name,sha,tree):
  b=a.read(name);assert hashlib.sha1(b'commit '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha and b.splitlines()[0]==('tree '+tree).encode()
 sources=[];metadata=[]
 for actor in ['C','S','M']:
  q=json.loads(code.read(actor+'120.json'));assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree'];assert json.loads(code.read(actor+'_CONTROLS120.json'))['count']==465;commit(code,actor+'_RAW_COMMIT120.bin',ca[actor],ca['actual_tree']);q=copy.deepcopy(q);q.pop('actual_head');q['scope'].pop('actual_head');sources.append(q)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE120_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M'];assert m['current120_profiles']==6 and m['current120_thermal_prefixes']==72 and m['current120_directed_cold_refusals']==144 and m['current120_digest_vectors']==222 and m['prior116_actual_thermal_prefixes']==2782 and m['unchanged_default_compile_inputs']==290
  assert not m['sealed_code_or_science_owner_executed'] and m['compiler_executions']==m['model_executions']==0 and not m['whole_SWAP_energy_qualified'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS120_V1.json'))['count']==10;commit(meta,'METADATA_'+actor+'_RAW_COMMIT120.bin',ma[actor],ma['actual_tree']);m.pop('actual_metadata_head');metadata.append(m)
 assert sources[0]==sources[1]==sources[2] and metadata[0]==metadata[1]==metadata[2]
 q=sources[0];assert q['original_failed118_integrity_source_preserved_unqualified'] and q['original120_compile_only_refusal_preserved'] and not q['whole_SWAP_energy_qualified'] and not q['production_default_B1_patch_selected']
 return dict(status='ACTUAL120_GENUINE_C_S_M_SOURCE_AND_PURE_METADATA_SIGNATURES_PRESERVED',actual_code_M=ca['M'],actual_metadata_M=ma['M'],source_controls_per_actor=465,metadata_controls_per_actor=10,thermal_prefixes=72,directed_cold_refusals=144,directed_cold_accepted_manufactured=24,digest_vectors=222,omitted_live_restore_refusals=6,unchanged_default_compile_inputs=290,prior119=q['actual_retained_canonical119'],original_failed118_integrity_and120_compile_refusal_roles_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def selected(pins):
 prior=previous120(pins);original=RetainedArchive(pins['original_clock_refusal121']);clock=RetainedArchive(pins['forward_clock121']);state=RetainedArchive(pins['local_state121']);app=RetainedArchive(pins['internal_application121']);native=RetainedArchive(pins['native121']);states={};clocks={};applications={}
 for name in ['mod_soil_tissue_clock121','mod_joint_soil_tissue_state121']:
  path='src/process/'+name+'.f90';assert git('show','a6d2d7f2458178578c4a43a6831478bda690163a:'+path)==git('show','HEAD:'+path)
 assert git('show','a6d2d7f2458178578c4a43a6831478bda690163a:tests/nomacro_science121/internal_retry_wrapper.f90')==git('show','HEAD:tests/nomacro_science121/internal_retry_wrapper.f90')
 assert original.manifest['original119_physical_source_or_contract_changed'] is False and original.manifest['original_physical_duration_not_changed_as_workaround'] and not original.manifest['whole_SWAP_energy_qualified']
 for name in original.manifest['files']:original.read(name)
 for opt in ['O0','O2']:
  clocks['local/'+opt]=clock_read(lambda name:clock.read('raw/'+opt+'/'+name));states['local/'+opt]=read_profile(lambda name:state.read('raw/'+name),opt)
  assert same(states['local/'+opt],state.manifest['independent_read']['profiles'][opt])
 material=json.loads(app.read('input-binding/MATERIALIZATION116.json'));old=Archive(material['retained'])
 def local_image(name):
  prefix='work/science121-retained-energy112-cache-v1/'
  if name.startswith(prefix):
   row=material['materialized'][name.removeprefix(prefix)];b=old.read(row['logical']);assert H(b)==row['sha256'] and len(b)==row['bytes'];return b
  return app.read(name)
 def checkpoint(path):
  path=path.replace('\\','/');anchor='/science121-internal-application-raw-v1/';assert path.count(anchor)==1;return ImagePath(local_image,'positive-raw/'+path.split(anchor,1)[1])
 local=internal_read(ImagePath(local_image,'work'),ImagePath(local_image,'positive-raw'),ImagePath(local_image,'negative-raw'),None,original_read=old.read,material_binding=material,resolve_checkpoint=checkpoint)
 expected=app.manifest['independent_read'];assert same({k:v for k,v in local.items() if k!='actual_reader_source'},{k:v for k,v in expected.items() if k!='actual_reader_source'})
 for opt,profile in local['contexts'].items():applications['local/'+opt]=profile
 retained=native.manifest['independent_native_read'];custody=retained['original_custody'];assert custody['actual_source']=='a6d2d7f2458178578c4a43a6831478bda690163a' and custody['actual_run']==49302788499 and custody['actual_conclusion']=='success'
 for row in custody['original_HTTPs']:
  b=native.read('original-http/'+str(row['artifact'])+'.zip');assert len(b)==row['bytes'] and H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;host='Windows' if 'windows' in row['name'] else 'Ubuntu';fresh=native_read(z.read,custody['actual_source'],host)
  def normalize(q):
   q=copy.deepcopy(q);q['application'].pop('actual_reader_source');return q
  assert same(normalize(fresh),normalize(retained['hosts'][host]))
  for opt,profile in fresh['profiles'].items():states[host+'/'+opt]=profile['state'];clocks[host+'/'+opt]=profile['clock'];applications[host+'/'+opt]=fresh['application']['contexts'][opt]
 assert len(states)==len(clocks)==len(applications)==6
 counts={key:sum(p[key] for p in states.values()) for key in ['thermal_prefixes','directed_cold_refusals','directed_cold_accepted']};assert counts==dict(thermal_prefixes=72,directed_cold_refusals=144,directed_cold_accepted=24)
 thermal=sum(p['energy']['prefix111']['thermal_prefixes'] for p in applications.values());assert thermal==2782
 maximum=max(D(p['energy']['prefix111'][key]).copy_abs() for p in applications.values() for key in ['maximum_absolute_prefix_residual_J_cm2','maximum_absolute_local_residual_J_cm2']);assert maximum<=D('1e-9')
 return dict(status='CURRENT121_SIX_PROFILE_ORIGINAL_B1_INTERNAL_RETRY_NATIVE_COMPLETE_DECLARED_PREFIX_ENERGY_AND_OPTIONAL_FORWARD_CLOCK_WHOLE_STATE_COLD_PASS',previous120=prior,component_state_profiles=states,clock_profiles=clocks,actual_application_profiles=applications,**counts,actual_original_application_thermal_prefixes=thermal,actual_same_worker_internal_refusals=6,actual_same_worker_direct_retries=6,actual_omitted_private_restore_controls=6,actual_full_native_pairs_equal_original=6,original119_clock_refusals_preserved=2,new_exact_forward_clock_refusals=6,fixed_energy_gate_J_cm2='1e-9',maximum_actual_application_local_or_cumulative_energy_residual_J_cm2=str(maximum),manufactured_component_properties_not_original_crop_calorics=True,original_E112_actual_heat_owner_preserved=True,joint121_original_application_owner_selected=False,all_legacy_private_heap_qualified=False,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0,old_closed_owners_executed=False)
