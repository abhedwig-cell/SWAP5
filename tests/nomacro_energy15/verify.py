"""Composed current source owner; closed historical owners remain literal."""
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='1b78bb7c3b65dd79a2c6ce3259ecc1a34ddb830a'
SCIENCE='00344e96b2475cbbfb8e343774b4378e27d52542'
DATA='c61165b2e0f747bf649387a55d6e1c8b6e652543'
SEAL='687f969cddd0b3143e1cde04e7b650e1cd53bf6b'
PREFIX='integration/nomacro-energy15/'
SELF='tests/nomacro_energy15/verify.py'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy15/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy15/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy15.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy15.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy15/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy15/verify.py'
        spec=importlib.util.spec_from_file_location('energy15_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    q=json.loads(blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json'))
    assert blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json')==blob(SCIENCE,PREFIX+'SOURCE_INVERSES_V1.json')
    assert q['baseline']==BASE and set(q['files'])=={'src/process/mod_soil_energy08.f90'}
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
        name=raw.decode();assert (name.startswith(('tests/nomacro_energy15/',PREFIX)) or name in
        {'.github/workflows/nomacro-energy15.yml','src/process/mod_bare_surface_energy15.f90'}),name
    for name in ('.github/workflows/nomacro-energy15.yml','tests/nomacro_energy15/run.py',
      'tests/nomacro_energy15/source.py','src/process/mod_bare_surface_energy15.f90'):
        assert blob('HEAD',name)==blob(SCIENCE,name),name
    return True
def publication_dependencies_unchanged():
    preservation();return True
def verify(output):
    preservation();assert SEAL!='0'*40 and DATA!='0'*40
    git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA}
    assert set(sealed)-ex==set(current)-ex
    for raw,row in current.items():
        name=raw.decode()
        if name in METADATA:continue
        if name==SELF:
            normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
        else:assert row==sealed[raw],('Sealed source changed',name)
    # Actual predecessor metadata scopes; never execute its closed source owner
    # at this different kernel/HEAD. Its unchanged physical leaves stay sealed.
    prior=blob('93987dc2d66e8408b5d300402f33dc68b6708d3f','integration/nomacro-energy14/AUDIT/ENERGY14_METADATA_SCOPE_V1.zip')
    assert H(prior)=='a830b8c08a4d341b35c69c1ff770a87991b0d97e14ca3fb9827dbb8b6a6cfbca'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for label in ('C','S','M'):
            p=json.loads(z.read('METADATA_'+label+'_SCOPE.json'))
            assert p['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS'
            assert p['model_executions']==p['compiler_executions']==0 and p['all_other_source_inputs_workflows_docs_and_archives_literal']
        assert p['actual_head']==BASE and p['actual_final_code']=='35fc8bd78fd9c884ec29b4d11d6c8222e0d1a0b0'
    raw=blob(DATA,PREFIX+'RAW/ENERGY15_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256'] and len(raw)==custody['bytes'] and custody['original_source']==SCIENCE
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for name,pin in manifest['files'].items():
            body=z.read(name);assert len(body)==pin['bytes'] and H(body)==pin['sha256']
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==47951307239 and run['head_sha']==SCIENCE
        assert run['status']=='completed' and run['conclusion']=='cancelled'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4
        assert sum(job['conclusion']=='success' for job in jobs)==3
        for job in jobs:
            assert job['status']=='completed'
            if job['id']==147089803631:
                assert job['conclusion']=='cancelled'
                assert job['name']=='surface (windows-2022, O2)'
                assert all(step['status']=='completed' and step['conclusion']=='success' for step in job['steps'])
            else:assert job['conclusion']=='success'
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        from read_http import read
        for item in metadata:
            assert item['workflow_run']['head_sha']==SCIENCE and item['workflow_run']['id']==47951307239
            body=z.read('audit/'+str(item['id'])+'.zip');assert H(body)==item['digest'].removeprefix('sha256:')
            reports.append(read(body,SCIENCE))
        for opt in ('O0','O2'):
            p=json.loads(z.read('local/'+opt+'/qualified-v3/RESULT.json'))
            assert p['status']=='PASS_LOCAL_COUPLED_BARE_SOIL_CONTROL_NOT_GLOBAL_QUALIFICATION'
            assert p['actual_source']=='ed5846b86fd78c317cf23596f2a752685fccf23d' and p['working_tree_status']==''
    result=dict(status='ACTUAL_CURRENT_COUPLED_BARE_SOIL_SOURCE_AND_ORIGINAL_FOUR_HOST_ENERGY_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
      baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=47951307239,
      raw_data=DATA,raw_sha256=H(raw),raw_members_verified=len(manifest['files']),reports=reports,
      scientific_workflow_conclusion='cancelled',successful_scientific_jobs=3,
      Windows_O2_complete_qualified_observations_with_cancelled_lifecycle_retained=True,
      B1_original_adapter_default_release_native_schemas_closed_owners_preserved=True,
      model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,
      whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
