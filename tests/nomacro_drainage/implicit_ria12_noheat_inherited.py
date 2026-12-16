"""Retain actual admitted M20 and compare complete genuine source-only closures."""
from contextlib import ExitStack
import hashlib,json
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_noheat_source_inverse import R,PARENT,git

PREFIX='integration/f-ci/nomacro-complete01/'
PHYSICAL='82a75884aaf08bfe99c621afa779fe4a0f08b168'
DEFAULT='582a447e6e824a49aa365559c73b7bff6342d4d3'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def parent_admission():
    data=GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())
    name='IMPLICIT_RIA12_STATE20_MERGE_RECEIPT_V1.json';raw=(data/name).read_bytes()
    assert raw==git('show','f34d5959d687ff93f98e3076dcd4232f3e24905d:'+PREFIX+name)
    q=json.loads(raw);assert q['actual_merge']==PARENT and q['canonical_admission'] is True
    assert q['coadmission']['contexts']==1100 and q['coadmission']['exact_cold_windows']==3240
    assert git('rev-parse',PARENT+'^{tree}').decode().strip()==q['whole_tree']
    assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
    assert git('rev-parse',q['qualified_candidate']+'^{tree}').decode().strip()==q['whole_tree']
    with ExitStack() as stack:
        store=Archive(data,'IMPLICIT_RIA12_STATE20_ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==q['admission_archive']['sha256']=='a2ef3db518f6a8ab6b08930f5dc6dabd0be3bba30851a3dbd34ee56d4f79f25f'
        for role in ['PUBLIC','PUBLICATION']:
            stem='observations/IMPLICIT_RIA12_STATE20_ACTUAL_MERGE1_'+role+'_V1'
            observed=json.loads(store.get(stem+'.json'))
            assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
            assert observed['before']['head']==PARENT and observed['before']['tree']==q['whole_tree'] and observed['before']['status']==''
            assert observed['before']['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(observed['before']['original_project_files'])==56
            assert not store.get(stem+'.stderr.txt')
            for extension,item in q['actual_public_observations'][stem.split('/',1)[1]]['streams'].items():
                value=store.get(stem+'.'+extension);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
    return dict(admitted_parent=PARENT,inherited_admitted_contexts=1100,inherited_exact_cold_windows=3240,actual_public_and_ordinary_publication_pass=True,scientific_producer_identities_rebound=False,model_periods_replayed=0)


def preservation(proof):
    with ExitStack() as stack:
        store=Archive(proof,'IMPLICIT_RIA12_NOHEAT_STATE21_SOURCE_PRESERVATION_RAW_V1',stack)
        assert store.record['sha256']=='103e479d5d01d02e54c69c6e66290ded55d2d1fc0dacb844b436f237cf03f315'
        current=json.loads(store.get('observations/IMPLICIT_RIA12_NOHEAT_STATE21_CURRENT_REAL_EMISSIONS_V1.json'))
        assert current['actual_head']==PHYSICAL and len(current['contexts'])==60
        lookup={(v['family'],v['case'],v['optimization']):v for v in current['contexts']};assert len(lookup)==60
        comparisons=0
        for phase,revision,count in [('M20',PARENT,32),('DEFAULT582',DEFAULT,28)]:
            old=json.loads(store.get('observations/IMPLICIT_RIA12_NOHEAT_STATE21_'+phase+'_REAL_EMISSIONS_V1.json'))
            assert old['actual_head']==revision and len(old['contexts'])==count
            assert old['compiler_executions']==old['model_executions']==0 and old['source_or_HEAD_projected'] is False
            for before in old['contexts']:
                key=tuple(before[k] for k in ['family','case','optimization']);after=lookup[key]
                for field in ['inputs','options']:assert before[field]==after[field]
                for field in ['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']:
                    assert before['actual_emission'][field]==after['actual_emission'][field]
                for item,producer in [(before,revision),(after,PHYSICAL)]:
                    emission=item['actual_emission'];assert emission['actual_head']==producer
                    assert emission['compiler_executions']==emission['model_executions']==0
                suffix='/'.join(key)+'/'
                for name,digest in after['actual_emission']['generated'].items():
                    a=store.get('actual-emissions/'+phase+'/'+suffix+name);b=store.get('actual-emissions/CURRENT/'+suffix+name)
                    assert a==b and SHA(a)==digest
                for name,digest in after['inputs'].items():
                    assert SHA(store.get('actual-emissions/input-copies/'+key[0]+'/'+key[1]+'/'+name))==digest
                comparisons+=1
        assert comparisons==60 and not git('diff','--name-only',PHYSICAL,'HEAD','--','app','src','tools','reference')
    return dict(status='SIXTY_GENUINE_SOURCE_FLAGS_AND_SDK_CLOSURES_EXACT',contexts=60,actual_M20=PARENT,actual_default_source=DEFAULT,actual_current_emission_source=PHYSICAL,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0)
