"""Read actual predecessor admission without running its closed source owner."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science55.current_scope import blob,git,tree
H=lambda b:hashlib.sha256(b).hexdigest()
LEGACY_BASE='b41d3e09f08b03a5a4af2bbd567a2c3b76d9e748'
CODE='d23de1c43580f3ddc5ff4299023244bce881c47c'
META='16fef8273d466a5098a7922c00e3210163b88d71'

def ordinary(ref,path,pin):
    raw=blob(ref,path);assert H(raw)==pin
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    m=json.loads(z.read('MANIFEST.json'))
    for name,p in m['files'].items():
        b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
    return z,m


def predecessor():
    code,cm=ordinary(CODE,'integration/nomacro-science54/AUDIT/SCIENCE54_CODE_ADMISSION_RAW_V1.zip',
        '20d933e94a5747f7535eff258dee27cc07fbc0b5ed1fba4bba327ba0e51a0fad')
    meta,mm=ordinary(META,'integration/nomacro-science54/AUDIT/SCIENCE54_METADATA_SCOPE_V1.zip',
        'ddd9efc6cea0c502ffce8a17dc6a9c9028995b5c0f530c12b6af250b8c691418')
    a=cm['actual_admission'];ma=mm['actual_metadata']
    assert a['M']==ma['P']==mm['original_admitted_code_M']
    assert ma['M']==LEGACY_BASE and mm['code_custody_data']==CODE
    reports=[];scopes=[]
    for label in ['C','S','M']:
        actor=a[label]
        assert git('rev-parse',actor+'^{tree}').decode().strip()==a['actual_tree']
        assert code.read('actors/'+label+'.commit')==git('cat-file','commit',actor)
        r=json.loads(code.read('actors/'+label+'.json'))
        assert r['actual_head']==r['scope']['actual_head']==actor
        assert r['actual_tree']==a['actual_tree']
        n=copy.deepcopy(r);n.pop('actual_head');n['scope'].pop('actual_head');reports.append(n)
        actor=ma[label]
        assert git('rev-parse',actor+'^{tree}').decode().strip()==ma['actual_tree']
        assert meta.read('METADATA_'+label+'.commit')==git('cat-file','commit',actor)
        r=json.loads(meta.read('METADATA_ACTUAL_'+label+'.json'))
        assert r['actual_metadata_head']==actor and r['admitted_code_M']==a['M']
        r.pop('actual_metadata_head');scopes.append(r)
    assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
    for actors in [a,ma]:
        for label in ['S','M']:
            assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
        assert actors['premerge_guard_observed_zero_exit_before_separate_merge_call']
    changed=set(git('diff','--name-only',a['M'],LEGACY_BASE).decode().splitlines())
    assert changed=={'integration/nomacro-science54/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
    for label,name in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
        z=zipfile.ZipFile(io.BytesIO(code.read('audit/'+name)));assert z.testzip() is None
        paths=[p for p in z.namelist() if p.endswith('nomacro-science54.json')];assert len(paths)==1
        assert json.loads(z.read(paths[0]))==json.loads(code.read('actors/'+label+'.json'))
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5
    return dict(status='ACTUAL_CLOSED_SCIENCE54_GENUINE_CODE_AND_FOUR_METADATA_C_S_M_ORIGINAL_HTTP_EXACT',
        code_data=CODE,metadata_data=META,
        code_actors={k:a[k] for k in ['P','C','S','M','actual_tree']},
        metadata_actors={k:ma[k] for k in ['P','C','S','M','actual_tree']},
        retained_actual_M_report_sha256=H(code.read('actors/M.json')),
        all_prior_capabilities_preserved_by_original_actual_source_report=True,
        old_closed_owner_executed=False,old_owner_HEAD_projected=False,
        cancelled_jobs_not_new_scientific_PASS=True,compiler_executions=0,model_executions=0)

