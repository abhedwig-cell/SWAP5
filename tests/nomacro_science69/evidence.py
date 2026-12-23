"""Read immutable actual admissions and new raw evidence at their original identities."""
import copy,functools,io,json,zipfile
from tests.nomacro_science69.current_scope import git,blob,tree,H,BASE,MODEL
@functools.lru_cache(maxsize=None)
def archive(data,path,sha):
    raw=blob(data,path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
    for row in mf['files'].values():
        b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
    return z,mf
def member(z,mf,name):return z.read(mf['files'][name]['member'])
def predecessor68():
    data='f300667d0a23d00339c7334c04dbec406893ec3a';z,mf=archive(data,'integration/nomacro-science68/AUDIT/SCIENCE68_CODE_ADMISSION_RAW_V1.zip','051aaefe9bb121d6b05382ac33a35ea0d92722dfb23a7bd028c3dc433add1f1a')
    mz,mm=archive('64c1341a5762402612dbdf84f12543b0e674aebb','integration/nomacro-science68/AUDIT/SCIENCE68_METADATA_SCOPE_V1.zip','e46f01a145fdb6a7bc53d480728aac81d9b654ce95f139bf0dc96f429c1eb7ef')
    a=mf['actual_admission'];m=mm['actual_metadata_actors'];assert a['M']==m['P']=='b49194b89db3aa47b4f3edae0baae900abfdba04' and m['M']==BASE
    assert a['PR_selected_terminal_success']==12 and a['canonical_selected_terminal_success']==5
    reports=[];scopes=[]
    for label in ['C','S','M']:
        assert member(z,mf,label+'_RAW_COMMIT.bin')==git('cat-file','commit',a[label]);assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
        report=json.loads(member(z,mf,label+'.json'));assert report.pop('actual_head')==a[label] and report['scope'].pop('actual_head')==a[label];reports.append(report)
        assert member(mz,mm,'METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label])
        scope=json.loads(member(mz,mm,'METADATA_'+label+'_SCOPE68_V1.json'));assert scope.pop('actual_metadata_head')==m[label];scopes.append(scope)
    assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
    assert reports[2]['original_native_assertions_unchanged'] and reports[2]['original67_failure_not_promoted'] and not reports[2]['whole_SWAP_energy_qualified']
    before,after=tree(a['M']),tree(BASE);assert {p for p in set(before)|set(after) if before.get(p)!=after.get(p)}==set(m['changed_metadata_paths'])
    assert mm['hard_guard_observed_exit0_tool_chunk']=='05873d' and mm['separate_later_merge_performed']
    # FSI35's actual29-source native closure excludes the new joint seam.
    _,local=archive('02efacca26e40bae412356f5c1609f7bc9774202','integration/nomacro-science68/RAW/SCIENCE68_ORIGINAL_FSI35_LOCAL_O0_O2_V1.zip','b29be0f2e7e3dfa70cee871147efb0dba75c4122ea48091b1b080bb6f1117737')
    fsi=local['result'];assert MODEL not in fsi['source_pins'] and len(fsi['source_pins'])==29
    for path,row in fsi['source_pins'].items():assert tree('HEAD')[path]==tree(BASE)[path]
    return dict(status='ACTUAL68_CODE_C_GENUINE_S_M_AND_METADATA_ADMISSION_REUSED_AT_ORIGINAL_IDENTITIES',actual_code_M=a['M'],actual_metadata_M=BASE,code_data=data,metadata_data='64c1341a5762402612dbdf84f12543b0e674aebb',selected_PR_terminal_success=12,selected_canonical_terminal_success=5,FSI35_native_closure_29_source_files_unchanged=True,FSI35_native_repetition='NOT_SELECTED_IMPACT',original67_failed_postimage_remains_failed=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def qualified69():
    c=json.loads(blob('HEAD','integration/nomacro-science69/LOCAL_CUSTODY.json'));_,lm=archive(c['data'],c['path'],c['sha256']);local=lm['local_result']
    assert lm['local_O0_O2_independently_qualified'] and local['counts']==dict(accepted=180,water_refusal=180,late_heat_refusal=180,native_refusal=280)
    c=json.loads(blob('HEAD','integration/nomacro-science69/NATIVE_INDEPENDENT_CUSTODY.json'));z,mf=archive(c['data'],c['path'],c['sha256']);r=mf['result']
    assert r['native_four_bounded_lower_ports_qualified'] and r['counts']==dict(accepted=360,water_refusal=360,late_heat_refusal=360,native_refusal=560)
    assert r['actual_component_processes']==80 and r['actual_missing_inflow_donor_refusals']==144 and r['actual_nonfinite_before_water_refusals']==360
    assert r['all_own_cold_exact'] and r['O0_O2_full_native_exact_on_each_host'] and not r['cross_host_native_equality_claimed'] and r['original_failed_Ubuntu_jobs_preserved'] and r['Windows_success_reused_without_model_repetition']
    assert all(len(v)==1120 for v in r['O0_O2_full_native_frame_pairs'].values()) and set(r['O0_O2_full_native_frame_pairs'])=={'windows','ubuntu'}
    original=mf['original_HTTP_custody'];oz,om=archive(original['data'],original['path'],original['sha256']);download=json.loads(member(oz,om,'DOWNLOAD_ALL_ORIGINAL_MANIFEST.json'))
    assert len(download['artifacts'])==6 and om['first_failed_run_not_promoted'] and om['selected_successful_contexts']==4 and om['original_failed_contexts']==2
    assert sum(role.startswith('FAILED_UBUNTU_') for role in om['original_artifact_roles'].values())==2
    for artifact in download['artifacts']:
        raw=member(oz,om,str(artifact['id'])+'.zip');assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
        inner=zipfile.ZipFile(io.BytesIO(raw));assert inner.testzip() is None
        for name,row in download['files'][str(artifact['id'])+'.zip']['member_sha256'].items():b=inner.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
    assert not r['whole_SWAP_energy_qualified'] and r['historical_scientific_equivalence']=='NOT_QUALIFIED' and not r['original_B1_heat_defect_established'] and r['excluded_pair_actual_selections']==0
    return dict(status='EXACT_ORIGINAL_NATIVE_LOWER_BOUNDARY_ENERGY_AND_OWN_ROLLBACK_QUALIFIED',local_data=json.loads(blob('HEAD','integration/nomacro-science69/LOCAL_CUSTODY.json'))['data'],native_read_data=c['data'],original_HTTP_data=original['data'],actual_native_actors=r['actual_native_actors'],actual_independent_reader=r['actual_reader'],counts=r['counts'],actual_component_processes=80,all_own_cold_exact=True,all_own_refused_and_stale_parent_images_exact=True,O0_O2_full_native_pairs_per_host=1120,cross_host_native_equality_claimed=False,original_failed_Ubuntu_jobs_preserved=True,Windows_native_repetition_avoided=True,whole_SWAP_energy_qualified=False)
