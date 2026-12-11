"""Original admitted64 and actual65 proofs; never run a closed owner at new HEAD."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science65.current_scope import git,tree,blob,BASE
from tests.nomacro_science64.evidence import archive
H=lambda b:hashlib.sha256(b).hexdigest()

def predecessor():
    code,cm=archive('f1b59d90c493c61a8b9f51805abe0e6f738a67f9','integration/nomacro-science64/AUDIT/SCIENCE64_CODE_ADMISSION_RAW_V1.zip','60591169c9feb690db80f10eed4fc95856db9dd4a2ab403f47ecde4d71370125')
    meta,mm=archive('5956e23a945a873ea3168e486e6bba02565209ee','integration/nomacro-science64/AUDIT/SCIENCE64_METADATA_SCOPE_V1.zip','ba041f337a15515a7e2bc404375d00614a26380d2eedb51b0cd99042ebc39a36')
    a=cm['actual_admission'];m=mm['actual_metadata']
    assert a['M']==m['P']=='94e1461c26f1b582261bc5c1f991c4ab5ef3c8a3' and m['M']==BASE
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5
    assert a['premerge_guard_observed_zero_exit_before_separate_merge_call'] and m['premerge_guard_observed_zero_exit_before_separate_merge_call']
    assert a['original_PR_HTTP_equals_genuine_S'] and a['original_canonical_HTTP_equals_actual_M']
    reports=[]
    for label in ['C','S','M']:
        raw=code.read(cm['files'][label+'_RAW_COMMIT.bin']['member']);assert raw==git('cat-file','commit',a[label])
        assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
        r=json.loads(code.read(cm['files'][label+'.json']['member']))
        assert r.pop('actual_head')==a[label] and r['scope'].pop('actual_head')==a[label];reports.append(r)
        assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
    assert reports[0]==reports[1]==reports[2]
    r=reports[2];assert r['bounded_warm_pressure_preserving_input_boundary_qualified'] and not r['whole_SWAP_energy_qualified']
    assert not r['old_closed_owners_executed'] and not r['old_owner_HEAD_projected']
    old,new=tree(a['M']),tree(BASE);exceptions=set(m['changed_metadata_paths'])
    assert len(exceptions)==4 and set(old)-exceptions==set(new)-exceptions
    assert {p for p in set(old)|set(new) if old.get(p)!=new.get(p)}==exceptions
    assert all(v==new[p] for p,v in old.items() if p not in exceptions)
    return dict(status='ACTUAL_ADMITTED64_C_GENUINE_S_M_AND_FOUR_METADATA_SCOPE_PRESERVED',code_data='f1b59d90c493c61a8b9f51805abe0e6f738a67f9',metadata_data='5956e23a945a873ea3168e486e6bba02565209ee',
                actual_code_M=a['M'],actual_metadata_M=m['M'],actual_original_M_report_sha256=H(code.read(cm['files']['M.json']['member'])),
                prior_pressure_input_and_energy63_and_all_admitted_source_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False)

def native_water():
    z,mf=archive('d3315ef14c0979bf728ff2824d1111c64f04634a','integration/nomacro-science65/RAW/SCIENCE65_NATIVE_WATER_PACKET_INDEPENDENT_READ_V1.zip','24db89f0c370ca133e22947f845ee54589ff0d3b500b8557a650605007f2939c')
    r=json.loads(z.read(mf['files']['INDEPENDENT_NATIVE_WATER_PACKET65.json']['member']))
    assert r['bounded_water_packet_native_four_qualified'] and r['actual_native_actor']=='fac0c1277abceb40c4740220e257b8c9877b9555'
    assert r['actual_reader']=='0625cfdf00c3f92ee146d8ef976ded981c8040ef' and r['actual_receipts']==24 and r['specific_packet_refusals']==144 and r['actual_one_Newton_refusals']==24
    assert not r['joint_water_energy_coupling_qualified'] and not r['whole_SWAP_energy_qualified']
    p='src/process/mod_water_energy_packet65.f90';assert blob('HEAD',p)==blob(r['actual_native_actor'],p)
    return dict(status=r['status'],data='d3315ef14c0979bf728ff2824d1111c64f04634a',actual_native_actor=r['actual_native_actor'],actual_reader=r['actual_reader'],actual_receipts=24,specific_refusals=144,actual_one_Newton_refusals=24,whole_SWAP_energy_qualified=False)

def native_joint():
    z,mf=archive('923c146551f8798ce6ec3ca636cfde21d38cb2df','integration/nomacro-science65/RAW/SCIENCE65_NATIVE_FIXED_HISTORY_INDEPENDENT_READ_V2.zip','ed3fdf3725eedd5ee376ef57ab78876f62b9d802fcde9f87fa36851f60db1dd6')
    r=json.loads(z.read(mf['files']['INDEPENDENT_NATIVE_FIXED_HISTORY65_V2.json']['member']))
    actor='0bedc39b2ae69c76668138f270751f4e44bdab47';reader='501fb9938d9aac65014afb15f49085b6c0a6c9ed'
    assert r['actual_native_actor']==actor and r['actual_reader']==reader and r['native_fixed_history_joint_four_qualified'] and mf['native_fixed_history_joint_four_qualified']
    assert r['actual_accepted_intervals']==36 and r['actual_water_refusals']==36 and r['actual_late_heat_refusals']==36
    assert r['actual_component_processes']==8 and r['actual_full_parent_native_bytes']==816 and r['all_four_own_full_cold_continuations_exact'] and r['all_actual_refusal_beforeimages_exact']
    assert not r['whole_SWAP_energy_qualified'] and r['historical_scientific_equivalence']=='NOT_QUALIFIED'
    assert r['context_fixed_origins_and_shared_exterior_exact'] and r['all_twelve_actual_native_attempted_after_frames_each_route']
    assert r['actual_native_refusals_with_full_attempt_and_after']==48
    counter,cm=archive('88dec0d18359653f12b08fbdc7bc99c6213cd585','integration/nomacro-science65/RAW/SCIENCE65_COHERENT_NATIVE_HISTORY_COUNTEREXAMPLE_V1.zip','e71bb6dd3d922b72bd503b14d2431c3193be91dd913c4ef47599102032b97693')
    assert cm['whole_import_history_contract_counterexample'] and cm['actual_component_processes']==1 and cm['original_v1_native_pass_and_six_isolated_refusal_roles_preserved']
    c=r['original_HTTP_custody'];raw=git('show',c['data']+':'+c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256']
    outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None;original=json.loads(outer.read('MANIFEST.json'))
    runs=json.loads(outer.read('ORIGINAL_RUNS65.json'))['workflow_runs'];jobs=json.loads(outer.read('ORIGINAL_JOBS65.json'))['jobs']
    assert len(runs)==1 and runs[0]['id']==48717700030 and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
    assert len(jobs)==4 and all(j['run_id']==48717700030 and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
    methods=json.loads(blob(actor,'tests/nomacro_science65/JOINT_V2_READER_SOURCE_PATHS.json'))
    for p in methods:assert blob('HEAD',p)==blob(actor,p)==blob(reader,p)
    for route in r['routes']:
        a=route['artifact'];name=str(a['id'])+'.zip';entry=original['files'][name];body=outer.read(name)
        assert a==entry['original_artifact'] and len(body)==a['size_in_bytes'] and H(body)==a['digest'][7:]==entry['sha256'] and a['workflow_run']['head_sha']==actor
        inner=zipfile.ZipFile(io.BytesIO(body));assert inner.testzip() is None
        for path,pin in entry['member_sha256'].items():b=inner.read(path);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        source=json.loads(inner.read('JOINT_V2_SOURCE65.json'));assert source['actual_source']==actor and source['all_old_source_entries_literal_after_four_dispatch_inverses']
        for path,pin in source['source_snapshot_sha256'].items():
            b=inner.read('SOURCE_SNAPSHOT/'+path);assert b==blob(actor,path) and H(b)==pin
        current=copy.deepcopy(route['report']);past=json.loads(inner.read('JOINT_V2_PRODUCER_READ65.json'))
        assert current.pop('actual_reader')==reader and past.pop('actual_reader')==actor and current==past
        assert current['reader_source_frozen_during_read'] and current['counts']==dict(accepted=9,water_refusal=9,late_heat_refusal=9,native_refusal=12)
    return dict(status=r['status'],data='923c146551f8798ce6ec3ca636cfde21d38cb2df',actual_native_actor=actor,actual_reader=reader,
                actual_component_processes=8,actual_accepted_intervals=36,actual_water_refusals=36,actual_late_heat_refusals=36,
                actual_native_refusals_with_full_attempt_and_after=48,all_four_own_full_cold_exact=True,all_actual_refusal_beforeimages_exact=True,
                context_fixed_origins_and_shared_exterior_exact=True,all_twelve_attempted_and_after_frames_each_route=True,original_counterexample_preserved=True,
                actual_full_parent_native_bytes=816,current_model_and_reader_match_actual_qualified_dependencies=True,
                whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
