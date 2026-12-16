"""Actual72 source boundary, not a projected71 or canonical admission owner."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import blobs,git
ROOT=Path(__file__).resolve().parents[2]
BASE='3c265388d65cae38da91706463fcf58b101875df'
CANONICAL70='392723bf2973d6a72c8fe9c3d1bf4e4621d4551e'
H=lambda b:hashlib.sha256(b).hexdigest()

def tree(ref):
    return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def inverse(path,body,derivation):
    row=derivation['files'][path];assert H(body)==row['actual_sha256']
    text=body.decode()
    for edit in reversed(row['replacements']):
        assert text.count(edit['after'])==1
        text=text.replace(edit['after'],edit['before'],1)
    old=text.encode();assert H(old)==row['baseline_sha256']
    return old

def validate(now,read):
    contract=json.loads((ROOT/'tests/nomacro_science72/CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
    derivation=json.loads((ROOT/'tests/nomacro_science72/SOURCE_DERIVATION_V1.json').read_bytes())
    assert derivation['baseline']==BASE
    old=tree(BASE);before=blobs(BASE,derivation['files'])
    for path,entry in old.items():
        if path in derivation['files']:
            body=read(path);assert inverse(path,body,derivation)==before[path]
            public_types=lambda value:re.findall(br'(?ms)^ type,public::.*?^ end type\n',value)
            assert public_types(body)==public_types(before[path])
            assert now[path]=='100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
        elif path in contract.get('shared_inverse_insertions',{}):
            body=read(path)
            assert now[path]=='100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
            for insertion in contract['shared_inverse_insertions'][path]:
                value=insertion.encode();assert body.count(value)==1;body=body.replace(value,b'',1)
            assert body==git('show',BASE+':'+path),('Changed old shared admission body',path)
        else:assert now.get(path)==entry,('Changed old source, application or sealed owner',path)
    added=sorted(set(now)-set(old))
    for path in added:
        assert path.startswith(('tests/nomacro_science72/','integration/nomacro-science72/')) or path in contract['allowed_new_external_paths'],path
    for path,sha in contract['fixed_source_sha256'].items():assert H(read(path))==sha,path
    status=json.loads(read('integration/nomacro-science72/STATUS.json'))
    assert not status['whole_SWAP_energy_qualified'] and status['historical_scientific_equivalence']=='NOT_QUALIFIED'
    assert not status['original_B1_heat_defect_established'] and not status['universal_private_rollback_qualified']
    assert status['SWTILL1_with_SWBOTB9_excluded'] and status['excluded_pair_actual_selections']==0
    return dict(two_exact_optional_source_inverses=True,existing_public_type_blocks_literal=True,
                four_shared_dispatch_and_sparse_inverses_exact=True,
                all_other_baseline_paths_and_closed71_owners_literal=True,
                unchanged_profile62_and_caloric_and_actual_water_kernels=True,new_paths=added,
                whole_SWAP_energy_qualified=False,old_closed_owner_executed=False,old_owner_HEAD_projected=False)

def check():
    contract=json.loads((ROOT/'tests/nomacro_science72/CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[ref for ref in contract.get('retained_commits',[]) if subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
    actual=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
    contract=json.loads((ROOT/'tests/nomacro_science72/CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
    paths=sorted(set(contract['fixed_source_sha256'])|set(contract.get('shared_inverse_insertions',{}))|{'src/process/mod_surface_gas_energy63.f90','src/process/mod_joint_water_energy66.f90','integration/nomacro-science72/STATUS.json'})
    current=blobs(actual,paths)
    for path in ['app','reference','src/legacy']:
        assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)==git('rev-parse',CANONICAL70+':'+path)
    result=validate(tree(actual),lambda path:current[path])
    sys.path.insert(0,str(ROOT/'app/hybrid_water'))
    from fortran_build import closure
    units,_=closure('app/hybrid_water/project_window.f90')
    default_paths=[p.relative_to(ROOT).as_posix() for p in units]
    before,now=tree(CANONICAL70),tree(actual)
    assert all(p in before and now[p]==before[p] for p in default_paths)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    return dict(actual_head=actual,baseline=BASE,**result,predecessor71=predecessor71(),default_application_compile_closure_files=len(default_paths),
                default_application_complete_source_closure_literal=True,compiler_executions=0,model_executions=0)

def predecessor71():
    # Pure reverse-byte helper, not the closed71 owner/check and no HEAD projection.
    from tests.nomacro_science71.source_inverse import inverse as inverse71
    canonical,sealed=tree(CANONICAL70),tree(BASE)
    derivation=json.loads(git('show',BASE+':tests/nomacro_science71/SOURCE_DERIVATION_V1.json'))
    changed=derivation['files'];assert len(changed)==3
    for path,entry in canonical.items():
        if path in changed:assert inverse71(path,git('show',BASE+':'+path))==git('show',CANONICAL70+':'+path)
        else:assert sealed.get(path)==entry,('Undeclared71 predecessor change',path)
    allowed={'src/process/mod_open_water_ports71.f90','src/process/mod_surface_water_observation71.f90','src/process/mod_surface_port_energy71.f90','.github/workflows/nomacro-science71.yml','.github/workflows/nomacro-science71-sanitize.yml','.github/workflows/nomacro-science71-o2-probe.yml'}
    for path in set(sealed)-set(canonical):assert path.startswith(('tests/nomacro_science71/','integration/nomacro-science71/')) or path in allowed,path
    return dict(actual_closed71_source=BASE,actual_canonical70_source=CANONICAL70,three_original71_source_inverses_exact=True,all_other_canonical_entries_literal=True,closed_source_owners_executed=False,old_owner_HEAD_projected=False)
