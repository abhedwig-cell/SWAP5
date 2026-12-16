"""Reuse actual M22 admission and new exact default emissions, without historical model replay."""
from contextlib import ExitStack
import hashlib,json
from decimal import Decimal,localcontext
from ria12_active_source_inverse import R,PARENT,PREFIX,git
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
RECEIPT_SOURCE='987ac385c1091bc3df81260a6256964497290f53'
SOURCE_PRODUCER='4303d13090feb765135454f79fac659424b5a380'
COMPONENT_PRODUCER='aee587dc0c7422af0658b02c532a3caef9f5e5ec'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def parent_admission():
    proof=GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())
    name='IMPLICIT_RIA12_MEANS22_MERGE_RECEIPT_V1.json';raw=(proof/name).read_bytes()
    assert raw==git('show',RECEIPT_SOURCE+':'+PREFIX+name)
    q=json.loads(raw);assert q['actual_merge']==PARENT and q['canonical_admission'] is True
    assert q['coadmission']['contexts']==1404 and q['coadmission']['exact_cold_windows']==4152
    assert q['successful_PR_workflows']==15 and q['successful_PR_checks']==29 and q['canonical_push_workflows_success']==4
    assert q['original_default_day7_refusals_preserved']==2 and q['original_build_preflight_refusals_preserved']==4
    assert git('rev-parse',PARENT+'^{tree}').decode().strip()==q['whole_tree']
    assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
    assert git('rev-parse',q['qualified_candidate']+'^{tree}').decode().strip()==q['whole_tree']
    with ExitStack() as stack:
        store=Archive(proof,'IMPLICIT_RIA12_MEANS22_ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==q['admission_archive']['sha256']=='da2370aa70723b5428a55cb34bd8048a6be63f42f5d8380305435324172b8401'
        for role in ['PUBLIC','PUBLICATION']:
            name='IMPLICIT_RIA12_MEANS22_ACTUAL_MERGE1_'+role+'_V1';stem='observations/'+name
            observed=json.loads(store.get(stem+'.json'))
            assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
            assert observed['before']['head']==PARENT and observed['before']['tree']==q['whole_tree'] and observed['before']['status']==''
            assert observed['before']['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(observed['before']['original_project_files'])==56
            assert not store.get(stem+'.stderr.txt')
            for extension,item in q['actual_public_observations'][name]['streams'].items():
                value=store.get(stem+'.'+extension);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
        for name in store.names:store.get(name)
    return dict(admitted_parent=PARENT,inherited_admitted_contexts=1404,inherited_exact_cold_windows=4152,actual_public_and_ordinary_publication_pass=True,all_original_admission_members_verified=True,old_scientific_or_BUILD_identities_rebound=False,model_periods_replayed=0)


def preservation(proof):
    with ExitStack() as stack:
        current=Archive(proof,'RIA12_ACTIVE_CONSTITUTIVE23_SIGNED_SOURCE_COMPONENT_RAW_V3',stack)
        assert current.record['sha256']=='979edffc544aadbe232f33dda804af268fadfb370fbbcd5e3b51d7aaebf7b1ad'
        original=Archive(proof,'IMPLICIT_RIA12_MEANS22_PARENT_SOURCE_PRESERVATION_RAW_V1',stack)
        assert original.record['sha256']=='a14e4f07a12c2ef70b85029849f194f5ffdb8087f1da62fcf5eb3cb48379021d'
        old=json.loads(original.get('observations/IMPLICIT_RIA12_MEANS22_CURRENT_F30_PARENT_EMISSIONS_V1.json'))
        observed=json.loads(current.get('observations-and-controllers/RIA12_ACTIVE_CONSTITUTIVE23_DEFAULT_SIGNED_SOURCE_EMISSIONS_V2.json'))
        assert observed['status']=='ALL_ACTUAL_CURRENT_DEFAULT_SOURCE_EMISSIONS_PASS' and observed['actual_source']==SOURCE_PRODUCER
        key=lambda v:tuple(v[k] for k in ['family','case','optimization'])
        lookup={key(v):v for v in observed['contexts']};assert len(lookup)==len(old['contexts'])==64
        for before in old['contexts']:
            k=key(before);after=lookup[k]
            assert before['inputs']==after['inputs'] and before['options']==after['options']
            assert after['actual_emission']['actual_head']==SOURCE_PRODUCER
            assert after['actual_emission']['compiler_executions']==after['actual_emission']['model_executions']==0
            for field in ['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']:assert before['actual_emission'][field]==after['actual_emission'][field]
            for name,digest in after['actual_emission']['generated'].items():
                raw=current.get('actual-default-source/DEFAULT/'+'/'.join(k)+'/'+name)
                assert raw==original.get('actual-emissions/CURRENT_F30/'+'/'.join(k)+'/'+name) and SHA(raw)==digest
        assert not git('diff','--name-only',SOURCE_PRODUCER,'HEAD','--','app','src','tools','reference')
        for opt in ['O0','O2']:
            root='actual-signed-component/'+opt+'/'
            q=json.loads(current.get(root+'RESULT.json'))
            assert q['status']=='ACTUAL_COMMITTED_SIGNED_PRESSURE_RIA_COMPONENT_AND_NATIVE_PROVIDER_COMPILATION_PASS_NOT_RUNTIME_ADMITTED'
            assert q['actual_observer']==COMPONENT_PRODUCER and q['optimization']==opt
            assert q['whole_original_module_inverse'] and q['unchanged_original_physical_branch_rows']==6960 and q['declared_positive_pressure_reference_correction_rows']==48
            assert q['original_RIA_sha256']=='a8695bbcb45ae4967686ae4dfbb7e365e91658a190165e86487ee9e5f1ffa9b3'
            assert q['actual_input_or_model_pressure_heads_normalized'] is False and q['actual_native_provider_compilation'] is True
            for name in ['ria12_active_component.py','active_component.F90','source.py','manifest.json']:assert current.get(root+name)
            active=current.get(root+'actual-active-component.stdout').splitlines()
            original_rows=current.get(root+'actual-unchanged-original-reference.stdout').splitlines()
            prefix=b'UNCHANGED_ORIGINAL_RIA_VALUE '
            actual_rows=[v for v in active if v.startswith(prefix)];old_rows=[v for v in original_rows if v.startswith(prefix)]
            assert len(actual_rows)==len(old_rows)==7008
            same=corrected=0
            for after,before in zip(actual_rows,old_rows):
                a=after.decode().split();b=before.decode().split();assert a[:7]==b[:7]
                if Decimal(a[6])<=0 or int(a[2])==0 or Decimal(b[9])==0:
                    assert after==before;same+=1
                else:
                    assert Decimal(a[7])==Decimal(a[8])==Decimal(b[8]) and Decimal(a[9])==0 and a[10:]==b[10:];corrected+=1
            assert same==6960 and corrected==48
            derivative=[v.decode().split() for v in active if v.startswith(b'ACTIVE_RIA_DERIVATIVE_VALUE ')]
            assert len(derivative)==7008
            interior=[v for v in derivative if Decimal(v[5])>=0];assert len(interior)==6816
            with localcontext() as context:
                context.prec=80
                for v in interior:
                    analytic,fd=map(Decimal,v[3:5]);error=abs(analytic-fd)/max(abs(analytic),abs(fd),Decimal('1e-70'))
                    assert error<Decimal('2e-9') and Decimal(v[5])<Decimal('2e-9')
        refusal=json.loads(current.get('genuine-legacy-native-refusal/RESULT.json'))
        assert refusal['status']=='TWO_GENUINE_LEGACY_NATIVE_STREAMS_REFUSED_BY_ACTUAL_SIGNED_V2_BINARIES_BEFORE_MODEL_READY'
        assert len(refusal['records'])==2 and all(v['refused_before_HYBRID_READY'] and v['model_days']==0 for v in refusal['records'])
        for name in current.names:current.get(name)
    return dict(status='SIXTYFOUR_CURRENT_DEFAULT_COMPLETE_SOURCE_FLAGS_SDK_CLOSURES_EXACT_AND_SIGNED_COMPONENTS_PASS',contexts=64,actual_source_emitter=SOURCE_PRODUCER,actual_component_producer=COMPONENT_PRODUCER,original_consistent_rows_exact=13920,declared_positive_pressure_reference_corrections=96,genuine_legacy_native_stream_refusals=2,old_scientific_roles_or_identities_rebound=False,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0)
