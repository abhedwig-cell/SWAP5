"""Read genuine M21 admission and sixty-four actual parent/current source closures."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PARENT='574d6fa2952fde87cec6157cd7bf401f3a1e1ab8'
EMITTER='f30df293a4e20a8ddbb358a5517b28011048b373'
RECEIPT_SOURCE='8e771edb952a0212a8c40a792a6a65b251bdfea4'
PREFIX='integration/f-ci/nomacro-complete01/'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)

def parent_admission():
    data=GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())
    name='IMPLICIT_RIA12_NOHEAT_STATE21_MERGE_RECEIPT_V1.json';raw=(data/name).read_bytes()
    assert raw==git('show',RECEIPT_SOURCE+':'+PREFIX+name)
    q=json.loads(raw);assert q['actual_merge']==PARENT and q['canonical_admission'] is True
    assert q['coadmission']['contexts']==1164 and q['coadmission']['exact_cold_windows']==3432
    assert git('rev-parse',PARENT+'^{tree}').decode().strip()==q['whole_tree']
    assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
    assert git('rev-parse',q['qualified_candidate']+'^{tree}').decode().strip()==q['whole_tree']
    with ExitStack() as stack:
        store=Archive(data,'IMPLICIT_RIA12_NOHEAT_STATE21_ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==q['admission_archive']['sha256']=='2d2d67dd23ba9b9659cd9b132bed63677803fd93005cfce36d0be924243558c0'
        for role in ['PUBLIC','PUBLICATION']:
            name='IMPLICIT_RIA12_NOHEAT_STATE21_ACTUAL_MERGE1_'+role+'_V1';stem='observations/'+name
            observed=json.loads(store.get(stem+'.json'))
            assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
            assert observed['before']['head']==PARENT and observed['before']['tree']==q['whole_tree'] and observed['before']['status']==''
            assert observed['before']['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(observed['before']['original_project_files'])==56
            assert not store.get(stem+'.stderr.txt')
            for extension,item in q['actual_public_observations'][name]['streams'].items():
                value=store.get(stem+'.'+extension);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
    return dict(admitted_parent=PARENT,inherited_admitted_contexts=1164,inherited_exact_cold_windows=3432,actual_public_and_ordinary_publication_pass=True,scientific_producer_identities_rebound=False,model_periods_replayed=0)

def preservation(proof):
    with ExitStack() as stack:
        store=Archive(proof,'IMPLICIT_RIA12_MEANS22_PARENT_SOURCE_PRESERVATION_RAW_V1',stack)
        assert store.record['sha256']=='a14e4f07a12c2ef70b85029849f194f5ffdb8087f1da62fcf5eb3cb48379021d'
        old=json.loads(store.get('observations/IMPLICIT_RIA12_MEANS22_ACTUAL_M21_PARENT_EMISSIONS_V1.json'))
        current=json.loads(store.get('observations/IMPLICIT_RIA12_MEANS22_CURRENT_F30_PARENT_EMISSIONS_V1.json'))
        assert old['actual_head']==PARENT and current['actual_head']==EMITTER and len(old['contexts'])==len(current['contexts'])==64
        key=lambda v:tuple(v[k] for k in ['family','case','optimization'])
        current_emissions=current['contexts'];lookup={key(v):v for v in current_emissions};assert len(lookup)==64
        for before in old['contexts']:
            k=key(before);after=lookup[k]
            for field in ['inputs','options']:assert before[field]==after[field]
            for field in ['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']:
                assert before['actual_emission'][field]==after['actual_emission'][field]
            for item,producer in [(before,PARENT),(after,EMITTER)]:
                assert item['actual_emission']['actual_head']==producer
                assert item['actual_emission']['compiler_executions']==item['actual_emission']['model_executions']==0
            suffix='/'.join(k)+'/'
            for name,digest in after['actual_emission']['generated'].items():
                a=store.get('actual-emissions/ACTUAL_M21/'+suffix+name);b=store.get('actual-emissions/CURRENT_F30/'+suffix+name)
                assert a==b and SHA(a)==digest
            for name,digest in after['inputs'].items():
                assert SHA(store.get('actual-emissions/input-copies/'+k[0]+'/'+k[1]+'/'+name))==digest
        for name in store.names:store.get(name)
        current=Archive(proof,'IMPLICIT_RIA12_MEANS22_EVENT_SECOND_SOURCE_GUARD_RAW_V2',stack)
        assert current.record['sha256']=='285d4fd93b2492c5953bbc8d72d386d003edae8b4ba68bcfe68aed462acd5427'
        observed=json.loads(current.get('observations/IMPLICIT_RIA12_MEANS22_CURRENT_EVENT_V2_17C_PARENT_EMISSIONS_V1.json'))
        mapped=json.loads(current.get('observations/IMPLICIT_RIA12_MEANS22_EVENT_17C_DEFAULT_SOURCE_PRESERVATION_V2.json'))
        actual='17c487e2aed517cdea4c0056aefffb9eeab7b986'
        assert observed['actual_head']==mapped['actual_emission_source']==actual
        assert observed['compiler_executions']==observed['model_executions']==0 and observed['source_or_HEAD_projected'] is False
        assert mapped['retained_raw_commit']=='6e6db80ef4cae48b14ae61ac197173bed7e62705'
        assert mapped['retained_raw_archive_sha256']==store.record['sha256']
        lookup={key(v):v for v in observed['contexts']};mapping={key(v):v for v in mapped['contexts']}
        assert len(lookup)==len(mapping)==64
        for before in current_emissions:
            k=key(before);after=lookup[k];record=mapping[k]
            for field in ['inputs','options']:assert before[field]==after[field]
            for field in ['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']:
                assert before['actual_emission'][field]==after['actual_emission'][field]
            for name,item in record['complete_current_raw_files'].items():
                expected='actual-emissions/CURRENT_F30/'+'/'.join(k)+'/'+name
                assert item['retained_Git_member']==expected
                value=store.get(expected);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
            assert set(after['actual_emission']['generated'])<=set(record['complete_current_raw_files'])
        paths=git('diff','--name-only',actual,'HEAD','--','app','src','tools','reference').decode().splitlines()
        assert set(paths)=={'app/hybrid_water/ordinary_pond_source_guard.py','app/hybrid_water/ria12_event_closure.py'}
        path='app/hybrid_water/ria12_event_closure.py'
        before=git('show',actual+':'+path);after=git('show','HEAD:'+path)
        assert after.startswith(before) and after[len(before):].startswith(b'\n\ndef head_parent(')
        path='app/hybrid_water/ordinary_pond_source_guard.py'
        before=git('show',actual+':'+path);after=git('show','HEAD:'+path)
        hook=b'    from ria12_event_closure import head_parent as ria12_event_head_parent\n    source=ria12_event_head_parent(source,project)\n'
        assert after.count(hook)==1 and after.replace(hook,b'',1)==before
    return dict(status='SIXTYFOUR_GENUINE_PARENT_CURRENT_COMPLETE_SOURCE_FLAGS_SDK_CLOSURES_EXACT',contexts=64,actual_parent=PARENT,actual_initial_emission_source=EMITTER,actual_current_emission_source='17c487e2aed517cdea4c0056aefffb9eeab7b986',current_delta_validator_only=True,actual_original_raw_files_retained_once=True,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    q=dict(parent=parent_admission(),preservation=preservation(a.proof));a.output.write_bytes((json.dumps(q,indent=2)+'\n').encode());print('ACTUAL_M21_AND_SIXTYFOUR_SOURCE_CLOSURES_PASS',flush=True)
