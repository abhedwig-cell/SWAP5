"""Actual composed source owner for the separately qualified top-flux boundary."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='46fee4ca2205688a46838f12fc012929c2763104'
SCIENCE='46a19d7db9cc8b4164894824e7464665a5b56ca6'
DATA='03903ec227f442e5470773b23b6a6b733e4d70a4'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy10/'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy10/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy10/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy10.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy10.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy10/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy10/verify.py'
        spec=importlib.util.spec_from_file_location('energy10_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
SELF='tests/nomacro_energy10/verify.py'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}


def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    inverse=PREFIX+'SOURCE_INVERSES_V1.json';raw=blob('HEAD',inverse);assert raw==blob(SCIENCE,inverse)
    q=json.loads(raw);assert q['baseline']==BASE and set(q['files'])=={'app/soil_energy08/original_project.py','app/soil_energy08/original_temperature.f90'}
    for raw,header in old.items():
        name=raw.decode()
        if name==FCI:
            text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1
            assert text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
        elif name==PUBLICATION:
            text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1
            assert text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
        elif name in q['files']:
            pin=q['files'][name];actual=blob('HEAD',name);original=blob(BASE,name)
            assert actual==blob(SCIENCE,name) and H(actual)==pin['target_sha256'] and H(original)==pin['original_sha256']
            restored=actual.decode().splitlines(keepends=True)
            for edit in reversed(pin['edits']):
                i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
            assert ''.join(restored).encode()==original
        else:assert current.get(raw)==header,('Undeclared predecessor change',name)
    for raw in set(current)-set(old):
        name=raw.decode();assert name.startswith(('tests/nomacro_energy10/',PREFIX)) or name=='.github/workflows/nomacro-energy10.yml',name
    assert not git('diff',BASE,'HEAD','--','src','reference','app/hybrid_water','app/soil_energy09','tools')
    return True


def publication_dependencies_unchanged():
    preservation()
    assert not git('diff',BASE,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq')
    return True


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();preservation()
    assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');old,current=tree(SEAL),tree('HEAD');excluded={n.encode() for n in METADATA}
    assert set(old)-excluded==set(current)-excluded
    for raw,row in current.items():
        name=raw.decode()
        if name in METADATA:continue
        if name==SELF:
            normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
        else:assert old[raw]==row,('Sealed source changed',name)
    # Actual predecessor metadata C/S/M, never an old closed owner on this HEAD.
    prior=blob('480240dd0268a462bcbc01c6aff39644093f2388','integration/nomacro-energy09/AUDIT/ENERGY09_METADATA_SCOPE_V1.zip')
    assert H(prior)=='967c6832671dd77f874728555f10ee84db5231e3f138a0dc3b073cfded3aaab6'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for n in ('C','S','M'):
            q=json.loads(z.read('METADATA_'+n+'_SCOPE.json'));assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS'
        assert q['actual_head']==BASE and q['actual_final_code']=='4a020ffe4c30c85002385851bdae3121624fb2d3' and q['model_executions']==0
    raw=blob(DATA,PREFIX+'RAW/ENERGY10_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='d9368358b8d63c6c7c4ea0f7a54be5abe7f4109dfd4729a775e927c57ad5f1c7' and len(raw)==custody['bytes'] and custody['original_source']==SCIENCE
    a.output.parent.mkdir(parents=True,exist_ok=True);work=a.output.parent/'energy10-independent-read';work.mkdir(exist_ok=False)
    from read_http import read
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for n,pin in manifest['files'].items():
            b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        for row in metadata:
            assert row['workflow_run']['head_sha']==SCIENCE and row['workflow_run']['id']==47893333342
            name=str(row['id'])+'.zip';b=z.read('audit/'+name);sha=row['digest'].removeprefix('sha256:');assert H(b)==sha
            path=work/name;path.write_bytes(b);reports.append(read(path,work/(name+'-read'),SCIENCE,sha))
        for n in ['local/O0/application/RESULT.json','local/O2/qualification/application/RESULT.json']:
            q=json.loads(z.read(n));assert q['status']=='REAL_TOP_FLUX_FULL_ENERGY_CACHE_NATIVE_AND_CUMULATIVE_ACCEPTANCE_PASS'
        for n in ['local/O0/changed-TGS-input/RESULT.json','local/O2/qualification/changed-TGS-input/RESULT.json']:
            q=json.loads(z.read(n));assert q['status']=='ACTIVE_TGS_CHANGED_INPUT_REFUSED_BEFORE_WORKER_PASS' and q['model_executions']==0
    result=dict(status='CURRENT_SOURCE_AND_INDEPENDENT_FOUR_HOST_TOP_FLUX_ENERGY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),predecessor=BASE,whole_predecessor_literal_after_exact_application_and_two_dispatch_inverses=True,old_B1_SRC_reference_hybrid_and_cumulative_guard_literal=True,source_or_HEAD_projected=False,original_science_source=SCIENCE,data_commit=DATA,all_raw_members_read_back=len(manifest['files']),independent_original_HTTP_reports=reports,model_executions=0,compiler_executions=0,canonical_admitted=False,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':main()
