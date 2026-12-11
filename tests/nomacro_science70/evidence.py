"""Read actual predecessor admissions and affected-port evidence without replay."""
import functools,io,json,zipfile
from tests.nomacro_science70.current_scope import git,blob,tree,H,BASE

@functools.lru_cache(maxsize=None)
def archive(data,path,sha):
    raw=blob(data,path);assert H(raw)==sha
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    mf=json.loads(z.read('MANIFEST.json'))
    for row in mf['files'].values():
        b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
    return z,mf

def member(z,mf,name):return z.read(mf['files'][name]['member'])

def predecessor69():
    data='951bea3dd45676bf3a950d8d60466e3fdc5ed70f'
    z,mf=archive(data,'integration/nomacro-science69/AUDIT/SCIENCE69_CODE_ADMISSION_RAW_V1.zip','7e590ad5e4c9d5f27f0e7f863c12bd79194226380bace5eed5950dea270d7df0')
    mz,mm=archive('28a6816bb02a66fece5f8aa24204114ebbafe47f','integration/nomacro-science69/AUDIT/SCIENCE69_METADATA_SCOPE_V1.zip','081125f9c904167f31c2c96a46c72c026e4144fdce9eaf66af55ad9ccf274139')
    a=mf['actual_admission'];m=mm['actual_metadata_actors']
    assert a['M']==m['P']=='b4ee348f4341231591acd617d60ec321ed6a5610' and m['M']==BASE
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==4
    reports=[];scopes=[]
    for label in ['C','S','M']:
        assert member(z,mf,label+'_RAW_COMMIT.bin')==git('cat-file','commit',a[label])
        assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
        r=json.loads(member(z,mf,label+'.json'));assert r.pop('actual_head')==a[label] and r['scope'].pop('actual_head')==a[label];reports.append(r)
        assert member(mz,mm,'METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label])
        scope=json.loads(member(mz,mm,'METADATA_'+label+'_SCOPE69_V1.json'));assert scope.pop('actual_metadata_head')==m[label];scopes.append(scope)
    assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
    assert reports[2]['bounded_signed_lower_boundary_energy_qualified'] and reports[2]['original67_failure_not_promoted']
    assert reports[2]['old_closed_owners_executed'] is False and not reports[2]['whole_SWAP_energy_qualified']
    before,after=tree(a['M']),tree(BASE)
    assert {p for p in set(before)|set(after) if before.get(p)!=after.get(p)}==set(m['changed_metadata_paths'])
    assert mm['hard_guard_observed_exit0_tool_chunk']=='e81dbe' and mm['separate_later_merge_performed']
    _,local=archive('02efacca26e40bae412356f5c1609f7bc9774202','integration/nomacro-science68/RAW/SCIENCE68_ORIGINAL_FSI35_LOCAL_O0_O2_V1.zip','b29be0f2e7e3dfa70cee871147efb0dba75c4122ea48091b1b080bb6f1117737')
    fsi=local['result'];assert len(fsi['source_pins'])==29
    for path in fsi['source_pins']:assert tree('HEAD')[path]==tree(BASE)[path]
    return dict(status='ACTUAL69_CODE_C_GENUINE_S_M_AND_METADATA_REUSED_AT_ORIGINAL_IDENTITIES',actual_code_M=a['M'],actual_metadata_M=BASE,code_data=data,selected_PR_terminal_success=11,selected_canonical_terminal_success=4,FSI35_native_closure_29_source_files_unchanged=True,FSI35_native_repetition='NOT_SELECTED_IMPACT',unchanged_solver_and_signed_lower_boundary_campaigns='NOT_SELECTED_IMPACT',original67_failed_postimage_remains_failed=True,original69_Ubuntu_launch_failures_remain_failed=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False)

def qualified70():
    c=json.loads(blob('HEAD','integration/nomacro-science70/LOCAL_CUSTODY.json'))
    _,lm=archive(c['data'],c['path'],c['sha256']);local=lm['local_result']
    assert lm['local_O0_O2_independently_qualified'] and local['counts']==dict(accepted=72,water_refusal=72,late_heat_refusal=72,native_refusal=112)
    assert local['retained_zero_full_native_frame_pairs']==448 and local['current_O0_O2_full_native_frame_pairs']==556
    assert local['all_own_cold_exact'] and local['old_FSI10_root_argument_stays_zero'] and local['separate_FSI11_root_provider_used']
    c=json.loads(blob('HEAD','integration/nomacro-science70/NATIVE_INDEPENDENT_CUSTODY.json'))
    _,mf=archive(c['data'],c['path'],c['sha256']);r=mf['result']
    assert r['native_four_bounded_distributed_ports_qualified'] and r['counts']==dict(accepted=144,water_refusal=144,late_heat_refusal=144,native_refusal=224)
    assert r['features']==dict(root_active_rows=40,irrigation_active_rows=40,drainage_active_rows=40,bare_evaporation_rows=32,incoming_source_donor_refusals=40,root_input_refusals=288)
    assert r['actual_component_processes']==32 and r['native_distinct_malformed_inputs_summed_per_case']==216
    assert r['all_own_cold_exact'] and r['O0_O2_full_native_exact_on_each_host'] and not r['cross_host_native_equality_claimed']
    assert set(r['O0_O2_full_native_frame_pairs'])=={'windows','ubuntu'} and all(len(v)==556 for v in r['O0_O2_full_native_frame_pairs'].values())
    original=mf['original_HTTP_custody'];oz,om=archive(original['data'],original['path'],original['sha256'])
    download=json.loads(member(oz,om,'DOWNLOAD_MANIFEST.json'))
    assert len(download['artifacts'])==4 and om['selected_successful_contexts']==4 and om['original_failed_contexts']==0
    for artifact in download['artifacts']:
        raw=member(oz,om,str(artifact['id'])+'.zip');assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
        inner=zipfile.ZipFile(io.BytesIO(raw));assert inner.testzip() is None
        for name,row in download['files'][str(artifact['id'])+'.zip']['member_sha256'].items():
            b=inner.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
    assert not r['root_biology_or_plant_private_state_qualified'] and not r['whole_SWAP_energy_qualified'] and not r['original_B1_heat_defect_established']
    assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and r['excluded_pair_actual_selections']==0
    return dict(status='EXACT_ORIGINAL_NATIVE_DISTRIBUTED_PORT_ENERGY_AND_OWN_ROLLBACK_QUALIFIED',local_data=json.loads(blob('HEAD','integration/nomacro-science70/LOCAL_CUSTODY.json'))['data'],native_read_data=c['data'],original_HTTP_data=original['data'],actual_native_actors=r['actual_native_actors'],actual_independent_reader=r['actual_reader'],counts=r['counts'],features=r['features'],actual_component_processes=32,all_own_cold_exact=True,all_own_refused_and_stale_parent_images_exact=True,O0_O2_full_native_pairs_per_host=556,cross_host_native_equality_claimed=False,root_biology_or_plant_private_state_qualified=False,whole_SWAP_energy_qualified=False)
