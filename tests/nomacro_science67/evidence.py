"""Read actual predecessor admissions and original67 evidence at their identities."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science67.current_scope import git,tree,blob,BASE
from tests.nomacro_science67.source_inverse import inverse,PATH
from tests.nomacro_science66.evidence import archive,predecessor as retained65
H=lambda b:hashlib.sha256(b).hexdigest()
def predecessor66():
 retained65()
 z,cm=archive('ff787dea862d9369a389df170abb30b0881d4b1b','integration/nomacro-science66/AUDIT/SCIENCE66_CODE_ADMISSION_RAW_V1.zip','76b4cae84656035702e72489c0a8e9907468c709f4c12d2c4f12a8f1fecd01c1')
 mz,mm=archive('3e55731af6816f945b9c02635215d771ba92ebfe','integration/nomacro-science66/AUDIT/SCIENCE66_METADATA_SCOPE_V1.zip','54e2c5da91f83373b3783e92621fd8c30e485fd0b924c512f2698e8cb0ab25a2')
 a=cm['actual_admission'];m=mm['actual_metadata_actors'];assert a['M']==m['P']=='b6dd6ddb11b0ac8096c2dbd33f771d6e4cf4ffdc' and m['M']==BASE
 assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5 and a['premerge_guard_observed_zero_exit_before_separate_merge_call']
 assert mm['hard_guard_observed_exit0_tool_chunk']=='2ac1b8' and mm['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  assert z.read(cm['files'][label+'_RAW_COMMIT.bin']['member'])==git('cat-file','commit',a[label])
  assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
  r=json.loads(z.read(cm['files'][label+'.json']['member']));assert r.pop('actual_head')==a[label] and r['scope'].pop('actual_head')==a[label];reports.append(r)
  assert mz.read(mm['files']['METADATA_'+label+'_RAW_COMMIT.bin']['member'])==git('cat-file','commit',m[label])
  r=json.loads(mz.read(mm['files']['METADATA_'+label+'_SCOPE66_V1.json']['member']));assert r.pop('actual_metadata_head')==m[label];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert reports[2]['bounded_N2_N4_N34_full_selected_energy_qualified'] and reports[2]['bounded_own_internal_rollback_and_cold_qualified'] and not reports[2]['whole_SWAP_energy_qualified']
 old,new=tree(a['M']),tree(BASE);assert {p for p in set(old)|set(new) if old.get(p)!=new.get(p)}==set(m['changed_metadata_paths'])
 return dict(status='ACTUAL_ADMITTED66_C_GENUINE_S_M_AND_FOUR_METADATA_SCOPE_PRESERVED',actual_code_M=a['M'],actual_metadata_M=m['M'],code_data='ff787dea862d9369a389df170abb30b0881d4b1b',metadata_data='3e55731af6816f945b9c02635215d771ba92ebfe',old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def native67():
 _,local=archive('fc9f7af19ccb1af52749d7c6bb88f4ce39c7f68e','integration/nomacro-science67/RAW/SCIENCE67_LOCAL_WATER_ENERGY_AND_POISON_V1.zip','a6b3cc24094569525d96b5fab7144479eff007ec9c5efe067a8efcdca01d6c8c')
 assert local['final_local_N1_N2_O0_O2_qualified'] and local['ports_poison_O0_qualified'] and len(local['preservation']['N2_old66_frame_pairs'])==132
 _,counter=archive('d7a5747af930023a8417944abb6dc72d14475813','integration/nomacro-science67/RAW/SCIENCE67_UNCHANGED_N1_COUNTEREXAMPLE_V1.zip','273896e76e60d85a0e5325a30bfe2693ee0e4ded421eeed3fa9120dbf6b06917')
 assert counter['actual_N1_native_converged_with_missing_inflow'] and counter['readonly_observer_correctly_refuses'] and not counter['positive_N1_qualified'] and counter['source_correction_not_yet_made']
 z,mf=archive('2058582505d3b9f2deed1e2488c1e4d4d982cfe1','integration/nomacro-science67/RAW/SCIENCE67_NATIVE_WARM_INDEPENDENT_READ_V1.zip','c2b31b4c17388e0b4b9482687969fb7df061078b87a2df5cda070db42e61ecc7')
 r=json.loads(z.read(mf['files']['INDEPENDENT_NATIVE67_V1.json']['member']));actor='f87a285521441228c69c7522f8169b4d113b6443';reader='8f94294849db4657bbe8303754147ecdbfd9a15a'
 assert r['actual_native_actor']==actor and r['actual_reader']==reader and r['native_four_bounded_N1_N2_qualified'] and r['counts']==dict(accepted=72,water_refusal=72,late_heat_refusal=72,native_refusal=112)
 assert r['actual_component_processes']==44 and r['actual_additional_workspace_warmup_solves']==4 and r['native_distinct_malformed_inputs']==108
 assert r['all_own_cold_exact'] and r['O0_O2_full_native_exact_on_each_host'] and r['O0_O2_port_physical_payload_exact_on_each_host'] and not r['universal_workspace_byte_equality_claimed']
 for path in mf['reader_source_paths']:assert blob('HEAD',path)==blob(reader,path)
 c=mf['original_HTTP_custody'];raw=blob(c['data'],c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256'];outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None;original=json.loads(outer.read('MANIFEST.json'))
 runs=json.loads(outer.read('ORIGINAL_RUNS67.json'))['workflow_runs'];jobs=json.loads(outer.read('ORIGINAL_JOBS67.json'))['jobs'];assert len(runs)==1 and runs[0]['id']==48749375044 and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
 assert len(jobs)==4 and all(j['run_id']==48749375044 and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 for route in r['routes']:
  a=route['artifact'];name=str(a['id'])+'.zip';entry=original['files'][name];body=outer.read(name);assert a==entry['original_artifact'] and len(body)==a['size_in_bytes'] and H(body)==a['digest'][7:]==entry['sha256'] and a['workflow_run']['head_sha']==actor
  inner=zipfile.ZipFile(io.BytesIO(body));assert inner.testzip() is None
  for path,pin in entry['member_sha256'].items():b=inner.read(path);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
  source=json.loads(inner.read('SOURCE67.json'));assert source['actual_source']==actor and source['qualified_local_model_exact']
  for path,pin in source['source_snapshot_sha256'].items():b=inner.read('SOURCE_SNAPSHOT/'+path);assert H(b)==pin and b==blob(actor,path)
  build=json.loads(inner.read('compiled/BUILD.json'))
  for path,pin in build['canonical_compiled_model_source_sha256'].items():assert H(blob('HEAD',path))==pin and blob('HEAD',path)==blob(actor,path)
  for n,report in route['reports'].items():
   current=copy.deepcopy(report);past=json.loads(inner.read('PRODUCER_READ_N'+n+'.json'));assert current.pop('actual_reader')==reader and past.pop('actual_reader')==actor and current==past
   assert current['native_distinct_malformed_inputs']==(13 if n=='1' else 14) and current['all_fourteen_native_attempted_and_after_frames_read']
  current=copy.deepcopy(route['port_report']);past=json.loads(inner.read('PRODUCER_PORTS_READ.json'));assert current.pop('actual_independent_reader')==reader and past.pop('actual_independent_reader')==actor and current==past
  assert current['inactive_N1_scratch_poison_ignored'] and current['signed_top_and_bottom_and_balanced_controls_pass']
 assert not r['whole_SWAP_energy_qualified'] and r['excluded_pair_actual_selections']==0
 return dict(status=r['status'],data='2058582505d3b9f2deed1e2488c1e4d4d982cfe1',actual_native_actor=actor,actual_reader=reader,counts=r['counts'],actual_component_processes=44,actual_additional_workspace_warmup_solves=4,native_distinct_malformed_inputs=108,full_own_native_bytes=[728,816],all_own_cold_exact=True,all_actual_refusal_beforeimages_exact=True,O0_O2_native_exact_each_host=True,ports_physical_payload_exact=True,inactive_scratch_and_equation_diagnostics_separately_classified=True,universal_workspace_byte_equality_claimed=False,original_N1_counterexample_preserved=True,whole_SWAP_energy_qualified=False)

def inherited66():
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
  for path,pin in build['canonical_compiled_model_source_sha256'].items():
   current=blob('HEAD',path)
   if path==PATH:current=inverse(current)
   assert H(current)==pin and current==blob(actor,path)
  for n,report in route['reports'].items():
   current=copy.deepcopy(report);past=json.loads(inner.read('PRODUCER_READ_N'+n+'.json'));assert current.pop('actual_reader')==reader and past.pop('actual_reader')==actor and current==past
   assert current['counts']==dict(accepted=9,water_refusal=9,late_heat_refusal=9,native_refusal=14) and current['all_fourteen_native_attempted_and_after_frames_read']
 return dict(status=r['status'],data='64d98496c3c6f9d4ada1ccc5389ea0d845f8f58b',actual_native_actor=actor,actual_reader=reader,
  counts=r['counts'],actual_component_processes=24,full_own_native_bytes=[816,992,3632],all_own_cold_exact=True,all_actual_refusal_beforeimages_exact=True,
  O0_O2_native_exact_each_host=True,original_H_theta_T_time_geometry_material_exact=True,old_default_preservation_in_local_custody='b4e882af1cbe66e935a8fc036894ba2f17f41b5c',whole_SWAP_energy_qualified=False)
