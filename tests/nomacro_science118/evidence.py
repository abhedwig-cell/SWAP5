"""Read exact previous117 admissions and current118 physical/state byte proofs."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.inspect import same
from tests.nomacro_science118.inspect import read_profile
from tests.nomacro_science118.fresh_native import inspect as native

def previous117(pins):
    recovery=pins['previous_actual117_recovery'];raw=git('cat-file','blob',recovery['data']+':'+recovery['path'])
    assert len(raw)==recovery['bytes'] and H(raw)==recovery['sha256'];final=json.loads(raw)
    assert final['canonical_metadata']=='4bec9bd860b6ff1eec545f1074345108856e5bf0' and final['scientific_code_authority']=='60fdc070bc6d5b2c6f1060fbaeeb3ede765539b3'
    assert same(pins['previous117_admissions'],{k:final['pins'][k] for k in ['code117','metadata117']})
    code=RetainedArchive(pins['previous117_admissions']['code117']);meta=RetainedArchive(pins['previous117_admissions']['metadata117'])
    ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
    assert ca['M']==ma['P']==final['scientific_code_authority'] and ma['M']==final['canonical_metadata']
    assert ca['PR']==2103 and ma['PR']==2104 and ca['hard_guard_observed_tool_chunk']=='040e70' and ma['hard_guard_observed_tool_chunk']=='7e879f'
    assert ca['canonical_admitted'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
    for archive in [code,meta]:
        for name in archive.manifest['files']:archive.read(name)
    def commit(archive,name,sha,tree):
        b=archive.read(name);assert hashlib.sha1(b'commit '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha and b.splitlines()[0]==('tree '+tree).encode()
    source=[];metadata=[]
    for actor in ['C','S','M']:
        q=json.loads(code.read(actor+'117.json'));assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree']
        assert json.loads(code.read(actor+'_CONTROLS117.json'))['count']==398
        commit(code,actor+'_RAW_COMMIT117.bin',ca[actor],ca['actual_tree']);q=copy.deepcopy(q);q.pop('actual_head');q['scope'].pop('actual_head');source.append(q)
        m=json.loads(meta.read('METADATA_'+actor+'_SCOPE117_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M']
        assert m['current117_thermal_prefixes']==768 and m['prior116_actual_thermal_prefixes']==2782 and not m['sealed_code_or_science_owner_executed']
        assert m['compiler_executions']==m['model_executions']==0 and not m['whole_SWAP_energy_qualified']
        assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS117_V1.json'))['count']==10
        commit(meta,'METADATA_'+actor+'_RAW_COMMIT117.bin',ma[actor],ma['actual_tree']);m.pop('actual_metadata_head');metadata.append(m)
    assert source[0]==source[1]==source[2] and metadata[0]==metadata[1]==metadata[2]
    q=source[0];science=q['current_selected117'];assert science['positive_scenarios']==60 and science['refused_scenarios']==156 and science['thermal_prefixes']==768
    assert q['actual_retained_canonical116']['actual_thermal_prefixes']==2782 and q['actual_retained_canonical116']['original_sealed_wrong_summary_count']==2778
    assert q['new_optional_finite_tissue_component_qualified'] and not q['new_default_physical_model_selected'] and not q['whole_SWAP_energy_qualified']
    return dict(status='ACTUAL117_GENUINE_SOURCE_AND_PURE_METADATA_SIGNATURES_WITH_EXPLICIT116_ERRATUM_PRESERVED',
                actual_code_M=ca['M'],actual_metadata_M=ma['M'],source_controls_per_actor=398,metadata_controls_per_actor=10,
                positive_scenarios=60,refused_scenarios=156,thermal_prefixes=768,prior116_actual_thermal_prefixes=2782,original116_wrong_summary_count=2778,
                old_closed_owners_executed=False,old_owner_HEAD_projected=False,all_original_failure_censor_unequal_and_wrong_summary_roles_preserved=True,
                compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def selected(pins):
    prior=previous117(pins);original=RetainedArchive(pins['original_pre_fix118'])
    assert not original.manifest['new118_state_qualified'] and not original.manifest['canonical_admitted']
    assert original.read('raw/O2/warm/STATE_ACCEPTED.bin')[128:]==bytes(8)
    a=RetainedArchive(pins['local118']);n=RetainedArchive(pins['native118'])
    for archive in [original,a,n]:
        for name in archive.manifest['files']:archive.read(name)
    independent=a.manifest['actual_independent_read'];compat=a.manifest['exact_original_compatibility']
    assert compat['only_new_CRC_function_and_immutable_table_changed'] and compat['original_O0_files_exact']==256 and compat['original_O2_physical_state_bodies_exact']==100
    profiles={}
    for opt in ['O0','O2']:
        q=read_profile(a.read,'raw/'+opt);assert same(q,independent['profiles'][opt]);profiles['local/'+opt]=q
    raw=n.manifest['independent_native_read'];custody=raw['original_custody']
    assert custody['actual_source']=='3222e20a558abd6953be086e598cb6db46a2db21' and custody['actual_run']==49255243244
    paths=['src/process/mod_finite_tissue_state118.f90',*[f'tests/nomacro_science118/{p}' for p in ['driver.f90','cold_fixtures.py','inspect.py','run.py','prepare.py','native118.py']]]
    for p in paths:assert git('cat-file','blob',custody['actual_source']+':'+p)==git('cat-file','blob','HEAD:'+p)
    for row in custody['original_HTTPs']:
        b=n.read('original-http/'+str(row['artifact'])+'.zip');assert len(b)==row['bytes'] and H(b)==row['sha256']
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;host='Windows' if 'windows' in row['name'] else 'Ubuntu'
        fresh=native(z.read,custody['actual_source'],host);assert same(fresh,raw['hosts'][host])
        for opt,q in fresh['profiles'].items():profiles[host+'/'+opt]=q
    assert len(profiles)==6
    counts={k:sum(p[k] for p in profiles.values()) for k in ['positive_trials','refused_trials','accepted_commits','refused_commits','directed_cold_refusals','directed_cold_accepted','thermal_prefixes']}
    assert counts==dict(positive_trials=90,refused_trials=66,accepted_commits=84,refused_commits=42,directed_cold_refusals=90,directed_cold_accepted=18,thermal_prefixes=48)
    return dict(status='CURRENT118_SIX_PROFILE_PRIVATE_STATE_ATOMIC_REFUSAL_EXACT_COLD_AND_SENSIBLE_ENERGY_ACTUAL_BYTES_READ',previous117=prior,
                profiles=profiles,**counts,exact_local_CRC_only_source_inverse=compat,original_failed_O2_state_crc='0000000000000000',original_failed_source_preserved_unqualified=True,
                application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,compiler_executions=0,model_executions=0)
