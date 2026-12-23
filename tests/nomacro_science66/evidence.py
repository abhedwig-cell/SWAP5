"""Actual admitted65 and original native66 bytes, with original source identities."""
import copy,functools,hashlib,io,json,zipfile
from tests.nomacro_science66.current_scope import git,tree,blob,BASE
H=lambda b:hashlib.sha256(b).hexdigest()
@functools.lru_cache(maxsize=None)
def archive(ref,path,sha):
 raw=blob(ref,path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,p in mf['files'].items():b=z.read(p.get('member',name));assert len(b)==p['bytes'] and H(b)==p['sha256'],name
 return z,mf
def predecessor():
 z,cm=archive('57c0a4a59e44d8bdbc9cbb20426fca744c84ff58','integration/nomacro-science65/AUDIT/SCIENCE65_CODE_ADMISSION_RAW_V1.zip','5f9a9010339823718a2f33bfd2f924d3412b4661fc4368821a377a291acb2834')
 _,mm=archive('a10f0963eeb2633a7d6b0dd11d6a9f1b5cdf869a','integration/nomacro-science65/AUDIT/SCIENCE65_METADATA_SCOPE_V1.zip','67a62cbcd49b708048decad7a544150b5e9de6ff10b5e24b0ec4a20daf23d91f')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert a['M']==m['P']=='fd8174298fc92c1516a0ddbfb6c0a9dead6c93ef' and m['M']==BASE
 assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5
 assert a['premerge_guard_observed_zero_exit_before_separate_merge_call'] and m['premerge_guard_observed_zero_exit_before_separate_merge_call']
 assert a['original_PR_HTTP_equals_genuine_S'] and a['original_canonical_HTTP_equals_actual_M'];reports=[]
 for label in ['C','S','M']:
  assert z.read(cm['files'][label+'_RAW_COMMIT.bin']['member'])==git('cat-file','commit',a[label])
  assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
  r=json.loads(z.read(cm['files'][label+'.json']['member']));assert r.pop('actual_head')==a[label] and r['scope'].pop('actual_head')==a[label];reports.append(r)
  assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
 assert reports[0]==reports[1]==reports[2] and reports[2]['bounded_warm_N2_joint_full_energy_qualified']
 assert reports[2]['bounded_own_internal_rollback_and_cold_qualified'] and not reports[2]['whole_SWAP_energy_qualified']
 old,new=tree(a['M']),tree(BASE);exceptions=set(m['changed_metadata_paths']);assert len(exceptions)==4
 assert {p for p in set(old)|set(new) if old.get(p)!=new.get(p)}==exceptions
 assert not reports[2]['old_closed_owners_executed'] and not reports[2]['old_owner_HEAD_projected']
 return dict(status='ACTUAL_ADMITTED65_C_GENUINE_S_M_AND_METADATA_SCOPE_PRESERVED',code_data='57c0a4a59e44d8bdbc9cbb20426fca744c84ff58',metadata_data='a10f0963eeb2633a7d6b0dd11d6a9f1b5cdf869a',
  actual_code_M=a['M'],actual_metadata_M=m['M'],original_coherent_history_counterexample_preserved=a['original_V1_positives_and_actual_coherent_history_counterexample_preserved'],old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def native():
 _,local=archive('b4e882af1cbe66e935a8fc036894ba2f17f41b5c','integration/nomacro-science66/RAW/SCIENCE66_LOCAL_WARM_GENERIC_ENERGY_V1.zip','52dfd81ad20f03ca243867b77367ae7d307603f225e8c1183487646907588ef2')
 assert local['bounded_local_O0_O2_N2_N4_N34_qualified'] and local['counts']==dict(accepted=54,water_refusal=54,late_heat_refusal=54,native_refusal=84)
 preservation=local['default_preservation'];assert preservation['old_default_N2_retained65_exact_after_only_magic_and_context_ids'] and preservation['old_default_N2_N4_prior66_exact_after_only_context_ids'] and preservation['new_N2_N4_N34_O0_O2_native_bytes_exact']
 z,mf=archive('64d98496c3c6f9d4ada1ccc5389ea0d845f8f58b','integration/nomacro-science66/RAW/SCIENCE66_NATIVE_WARM_INDEPENDENT_READ_V1.zip','c2e20bdf98ef396c1941cee616a7a23c72b86f5e39faba1333b341e343032207')
 r=json.loads(z.read(mf['files']['INDEPENDENT_NATIVE_WARM66_V1.json']['member']));actor='c4658db6ae70c5cb3d1e5cabea44ac0d2e658a1d';reader='13e0cb2776c16727da2bdcf704198437743e4a4a'
 assert r['actual_native_actor']==actor and r['actual_reader']==reader and r['native_four_bounded_N2_N4_N34_qualified']
 assert r['counts']==dict(accepted=108,water_refusal=108,late_heat_refusal=108,native_refusal=168)
 assert r['actual_component_processes']==24 and r['all_own_cold_exact'] and r['O0_O2_full_native_exact_on_each_host']
 assert r['original_34_cell_input_boundary_exact'] and not r['whole_SWAP_energy_qualified'] and r['excluded_pair_actual_selections']==0
 for p in mf['reader_source_paths']:assert blob('HEAD',p)==blob(reader,p)
 c=mf['original_HTTP_custody'];raw=blob(c['data'],c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256'];outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None;original=json.loads(outer.read('MANIFEST.json'))
 runs=json.loads(outer.read('ORIGINAL_RUNS66.json'))['workflow_runs'];jobs=json.loads(outer.read('ORIGINAL_JOBS66.json'))['jobs']
 assert len(runs)==1 and runs[0]['id']==48734062066 and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
 assert len(jobs)==4 and all(j['run_id']==48734062066 and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 for route in r['routes']:
  a=route['artifact'];name=str(a['id'])+'.zip';entry=original['files'][name];body=outer.read(name)
  assert a==entry['original_artifact'] and len(body)==a['size_in_bytes'] and H(body)==a['digest'][7:]==entry['sha256'] and a['workflow_run']['head_sha']==actor
  inner=zipfile.ZipFile(io.BytesIO(body));assert inner.testzip() is None
  for path,pin in entry['member_sha256'].items():b=inner.read(path);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
  source=json.loads(inner.read('SOURCE66.json'));assert source['actual_source']==actor and source['qualified_local_model_exact']
  for path,pin in source['source_snapshot_sha256'].items():b=inner.read('SOURCE_SNAPSHOT/'+path);assert H(b)==pin and b==blob(actor,path)
  build=json.loads(inner.read('compiled/BUILD.json'))
  for path,pin in build['canonical_compiled_model_source_sha256'].items():assert H(blob('HEAD',path))==pin and blob('HEAD',path)==blob(actor,path)
  for n,report in route['reports'].items():
   current=copy.deepcopy(report);past=json.loads(inner.read('PRODUCER_READ_N'+n+'.json'));assert current.pop('actual_reader')==reader and past.pop('actual_reader')==actor and current==past
   assert current['counts']==dict(accepted=9,water_refusal=9,late_heat_refusal=9,native_refusal=14) and current['all_fourteen_native_attempted_and_after_frames_read']
 return dict(status=r['status'],data='64d98496c3c6f9d4ada1ccc5389ea0d845f8f58b',actual_native_actor=actor,actual_reader=reader,
  counts=r['counts'],actual_component_processes=24,full_own_native_bytes=[816,992,3632],all_own_cold_exact=True,all_actual_refusal_beforeimages_exact=True,
  O0_O2_native_exact_each_host=True,original_H_theta_T_time_geometry_material_exact=True,old_default_preservation_in_local_custody='b4e882af1cbe66e935a8fc036894ba2f17f41b5c',whole_SWAP_energy_qualified=False)
