"""Preserve actual canonical phase11 source and original bounded raw roles."""
import copy,hashlib,io,json,sys,types,zipfile
from pathlib import Path
from tests.nomacro_science55.current_scope import BASE,ROOT,blob,git,tree

def verify(output):
    assert BASE=='4a2af310e923d2db28ae276cb682b9b6022ccd85'
    code_M='38ab2049f3a7337848e3680a70233d70b82dfa24'
    assert git('show','-s','--format=%P',code_M).decode().split()==['b41d3e09f08b03a5a4af2bbd567a2c3b76d9e748','50d9d618b0c1710edd7f24431133dbfd123eae10']
    for name in ('data.py','read_case.py','preserve.py'):
        assert blob('HEAD','tests/macro_phase11/'+name)==blob(BASE,'tests/macro_phase11/'+name)
    sys.path.insert(0,str(ROOT/'tests/macro_phase11'))
    original=blob(BASE,'tests/macro_phase11/data.py').decode()
    old="(ROOT/'integration/macro-phase11/RAW_CUSTODY.json').read_text()"
    assert original.count(old)==1
    derived=original.replace(old,'source_custody_json',1)
    assert derived.replace('source_custody_json',old,1)==original
    module=types.ModuleType('science55_original_phase11_data')
    module.__file__=str(ROOT/'tests/macro_phase11/data.py')
    module.source_custody_json=blob('HEAD','integration/macro-phase11/RAW_CUSTODY.json').decode()
    exec(compile(derived,module.__file__,'exec'),module.__dict__)
    result=module.verify(output)
    assert result['data_commit']=='0712366677ae5f4dfd8f17998660683669dcd738'
    assert result['raw_roles']==213 and result['actual_source_roles']==1220
    assert result['complete']and result['four_host_optimization_native_images_exact']
    return dict(actual_canonical_M=code_M,actual_metadata_M=BASE,actual_code_C='50d9d618b0c1710edd7f24431133dbfd123eae10',
        PR=1987,original_bounded_science=result,
        actual_phase11_original_admission=admission(),
        immutable_reader_arithmetic_inverse_exact=True,
        sparse_custody_access_only_derived_from_actual_Git_object=True,
        original_reader_sha256=hashlib.sha256(original.encode()).hexdigest(),closed_source_owner_executed=False,
        closed_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)


def admission():
    ref='1619152b28bdae769df342612fc89348300a0286'
    raw=blob(ref,'integration/macro-phase11/ADMISSION_002.zip')
    H=lambda b:hashlib.sha256(b).hexdigest()
    assert H(raw)=='f34473cd27a0f674c47009564994652ffb1a6879b9e9b7dba38bbca3a989df20'
    actors={'C':'50d9d618b0c1710edd7f24431133dbfd123eae10','S':'a9417e0097e7b654820ced397e584ad494d1d407','M':'38ab2049f3a7337848e3680a70233d70b82dfa24'}
    P='b41d3e09f08b03a5a4af2bbd567a2c3b76d9e748'
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        assert z.testzip()is None
        manifest=json.loads(z.read('manifest.json'));assert len(manifest['files'])==22
        for row in manifest['files']:
            body=z.read(row['path']);assert len(body)==row['bytes']and H(body)==row['sha256']
        reports=[]
        for label,actor in actors.items():
            name='C_COMMIT.bin'if label=='C'else label+'_API.commit'
            assert z.read(name)==git('cat-file','commit',actor)
            report=json.loads(z.read(label+'_CURRENT.json'))
            assert report['actual_head']==report['source']['actual_head']==actor
            assert report['actual_tree']==report['source']['actual_tree']==git('rev-parse',actor+'^{tree}').decode().strip()
            assert report['native_calls']==report['compiler_calls']==0
            normal=copy.deepcopy(report);normal.pop('actual_head');normal['source'].pop('actual_head');reports.append(normal)
            if label!='C':assert git('show','-s','--format=%P',actor).decode().split()==[P,actors['C']]
            if label in ('C','M'):
                api=json.loads(z.read(label+'_FCI_API.json'))
                assert api['run']['head_sha']==actor and api['run']['conclusion']=='success'
                http=z.read(label+'_FCI_ARTIFACT.zip')
                with zipfile.ZipFile(io.BytesIO(http))as nested:
                    assert nested.testzip()is None
                    paths=[n for n in nested.namelist()if n.endswith('macro-phase11.json')];assert len(paths)==1
                    assert json.loads(nested.read(paths[0]))==report==json.loads(z.read(label+'_FCI_ORIGINAL_REPORT.json'))
        assert reports[0]==reports[1]==reports[2]
    assert git('show','-s','--format=%P',BASE).decode().split()==[actors['M'],'c61ac641dccd7671140ae6d898781e2ddaa18d98']
    changed=set(git('diff','--name-only',actors['M'],BASE).decode().splitlines())
    expected={'docs/science/MACRO_V5_ACTIVE_CROP09.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/CURRENT_STATUS.md','docs/status-a/TRACEABILITY.md'}|{'integration/macro-phase11/'+n for n in ('ADMISSION_CUSTODY.json','COVERAGE.md','RECOVERY.md','STATUS.json')}
    assert changed==expected
    before,current=tree(actors['M']),tree(BASE)
    assert {n:r for n,r in before.items()if n not in changed}=={n:r for n,r in current.items()if n not in changed}
    return dict(data=ref,actual_original_actors=actors,original_commit_bytes_and_reports_exact=True,
        original_C_M_HTTP_reports_exact=True,all_22_archive_roles_read=True,
        actual_metadata_M=BASE,exact_metadata_only_paths=sorted(changed),
        old_closed_owner_executed=False,old_owner_HEAD_projected=False,
        compiler_executions=0,model_executions=0)
