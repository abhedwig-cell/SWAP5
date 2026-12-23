"""Actual retained source signatures and new physical bytes; no sealed owners."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.inspect import LogicalPath,same
from tests.nomacro_science117.inspect import read_profile
from tests.nomacro_science117.relaxation import read as relaxation
from tests.nomacro_science117.fresh_native import inspect as native

def previous116(pins):
    recovery=pins['previous_actual116_recovery'];raw=git('cat-file','blob',recovery['data']+':'+recovery['path']);assert H(raw)==recovery['sha256']
    final=json.loads(raw);assert final['canonical_metadata']=='6ec8a9091fb4a0b718ecce0881df985f10fc7eb9'
    assert same(pins['previous116_admissions'],{k:final['pins'][k] for k in ['code116','metadata116','explicit_summary_erratum116']})
    archives={k:RetainedArchive(p) for k,p in pins['previous116_admissions'].items()}
    for a in archives.values():
        for n in a.manifest['files']:a.read(n)
    code=archives['code116'];ca=code.manifest['actual_admission'];errata=archives['explicit_summary_erratum116'];ma=errata.manifest['actual_metadata_actors']
    assert ca['M']==final['scientific_code_authority']=='af9e26c471764050dc2dfdb4200c1d96ba327de4'
    assert ca['PR']==2100 and ca['hard_guard_observed_tool_chunk']=='3ff5df' and ca['canonical_admitted']
    assert ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
    assert ma['PR']==2102 and ma['M']==final['canonical_metadata'] and ma['hard_guard_observed_tool_chunk']=='372686'
    source=[];metadata=[]
    def commit(a,name,sha,tree):
        b=a.read(name);assert hashlib.sha1(b'commit '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha and b.splitlines()[0]==('tree '+tree).encode()
    for actor in ['C','S','M']:
        q=json.loads(code.read(actor+'116.json'));assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree']
        assert json.loads(code.read(actor+'_CONTROLS116.json'))['count']==398
        commit(code,actor+'_RAW_COMMIT116.bin',ca[actor],ca['actual_tree']);q=copy.deepcopy(q);q.pop('actual_head');q['scope'].pop('actual_head');source.append(q)
        m=json.loads(errata.read('COUNT_METADATA_'+actor+'_SCOPE116_V1.json'))
        assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M']
        assert m['current116_thermal_prefixes']==2782 and m['aggregate_summary_erratum_explicit'] and not m['sealed_code_or_science_owner_executed']
        assert m['compiler_executions']==m['model_executions']==0 and not m['whole_SWAP_energy_qualified']
        assert json.loads(errata.read('COUNT_METADATA_'+actor+'_CONTROLS116_V1.json'))['count']==10
        commit(errata,'COUNT_METADATA_'+actor+'_RAW_COMMIT116.bin',ma[actor],ma['actual_tree']);m.pop('actual_metadata_head');metadata.append(m)
    assert source[0]==source[1]==source[2] and metadata[0]==metadata[1]==metadata[2]
    assert errata.manifest['erratum']['actual_derived_thermal_prefixes']==sum(final['qualification']['thermal_prefixes_by_profile'].values())==2782
    assert errata.manifest['erratum']['original_sealed_summary_count']==2778
    return dict(status='ACTUAL116_GENUINE_SOURCE_AND_EXPLICIT_COUNT_ERRATUM_SIGNATURES_PRESERVED',
                actual_code_M=ca['M'],actual_metadata_M=ma['M'],source_controls_per_actor=398,metadata_controls_per_actor=10,
                actual_thermal_prefixes=2782,original_sealed_wrong_summary_count=2778,
                same_legacy_worker_private_heap_restored=False,whole_SWAP_energy_qualified=False,
                all_original_failure_censor_unequal_and_wrong_summary_roles_preserved=True,
                old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)

def selected(pins):
    prior=previous116(pins);a=RetainedArchive(pins['local117']);n=RetainedArchive(pins['native117'])
    for archive in [a,n]:
        for name in archive.manifest['files']:archive.read(name)
    fixture=H(git('cat-file','blob','HEAD:tests/nomacro_science117/PHYSICAL_FIXTURE.json').replace(b'\r\n',b'\n'))
    profiles={};directory=LogicalPath(a.read,'raw')
    for opt in ['O0','O2']:
        main=read_profile(directory,opt,fixture);refine=relaxation(directory,opt)
        assert same(main,a.manifest['actual_independent_main']['profiles'][opt]) and same(refine,a.manifest['actual_independent_relaxation']['profiles'][opt])
        profiles['local/'+opt]=dict(main=main,relaxation=refine)
    original=n.manifest['independent_native_read'];custody=original['original_custody']
    assert custody['actual_source']=='648b5eda6da3a9819c6976378582f2818161f079' and custody['actual_run']==49235882533
    for row in custody['original_HTTPs']:
        b=n.read('original-http/'+str(row['artifact'])+'.zip');assert len(b)==row['bytes'] and H(b)==row['sha256']
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
        host='Windows' if 'windows' in row['name'] else 'Ubuntu';fresh=native(z.read,custody['actual_source'],host)
        assert same(fresh,original['hosts'][host])
        for opt,context in fresh['contexts'].items():profiles[host+'/'+opt]=context
    assert len(profiles)==6
    positive=sum(p['main']['positive_scenarios'] for p in profiles.values());refused=sum(p['main']['refused_scenarios'] for p in profiles.values())
    prefixes=sum(p['main']['thermal_prefixes']+p['relaxation']['thermal_prefixes'] for p in profiles.values())
    assert positive==60 and refused==156 and prefixes==768
    return dict(status='CURRENT117_SIX_PROFILES_FINITE_TISSUE_STOCK_MATERIAL_PORTS_OWNERSHIP_FIRST_LAW_AND_TRANSIENT_REFINEMENT_BYTES_READ',
                previous116=prior,profiles=profiles,positive_scenarios=positive,refused_scenarios=refused,thermal_prefixes=prefixes,
                original_periods_reexecuted=0,old_closed_owners_executed=False,compiler_executions=0,model_executions=0,
                application_native_publication_qualified=False,whole_crop_or_frost_or_historical_equivalence_qualified=False)
