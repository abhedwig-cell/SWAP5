"""Composed current source/physical owner; no closed owner at a false HEAD."""
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='998d4593656ab21aa3c01c763932edd6bb30c40d'
SCIENCE='f9a27900618b5a13aec250801f22122be256fc56'
DATA='3855c56fd53bc804511a314b3e849be69b36f145'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy16/'
SELF='tests/nomacro_energy16/verify.py'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy16/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy16/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy16.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy16.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy16/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy16/verify.py'
        spec=importlib.util.spec_from_file_location('energy16_current_scope',path)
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
    assert q['baseline']==BASE and len(q['files'])==7
    assert blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json')==blob(SCIENCE,PREFIX+'SOURCE_INVERSES_V1.json')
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
        name=raw.decode();assert (name.startswith(('tests/nomacro_energy16/',PREFIX)) or name in
        {'.github/workflows/nomacro-energy16.yml','app/soil_energy08/original_surface16.f90'}),name
    for name in ('.github/workflows/nomacro-energy16.yml','app/soil_energy08/original_surface16.f90',
      *['tests/nomacro_energy16/'+n for n in ('build.py','run.py','driver.f90','meteo.py','meteo_driver.f90','native.py','portable.py','source.py')]):
        assert blob('HEAD',name)==blob(SCIENCE,name),name
    return True
def publication_dependencies_unchanged():
    preservation();return True
def verify(output):
    preservation();assert SEAL!='0'*40
    git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA}
    assert set(sealed)-ex==set(current)-ex
    for raw,row in current.items():
        name=raw.decode()
        if name in METADATA:continue
        if name==SELF:
            normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
        else:assert row==sealed[raw],('Sealed source changed',name)
    prior=blob('86ac8984b9eb2b742fdc089b5cc580e00d48aeec','integration/nomacro-energy15/AUDIT/ENERGY15_METADATA_SCOPE_V1.zip')
    assert H(prior)=='91f506d5bcdaa2e99fd0c5c777bdadbfaf1e9f9fed64d3702ae469060a29809c'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for label in ('C','S','M'):
            q=json.loads(z.read('METADATA_'+label+'_SCOPE.json'))
            assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS'
            assert q['model_executions']==q['compiler_executions']==0 and q['original_cancelled_scientific_job_role_retained']
        assert q['actual_head']==BASE and q['actual_final_code']=='5b354f9a82c518ccced4b43603478e67c921b9b8'
    raw=blob(DATA,PREFIX+'RAW/ENERGY16_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='414f71979cf316ffe84e4ba027a935f20210204239ac15fde6b76b9c1f31f63b'
    assert len(raw)==custody['bytes']==67737465 and custody['original_source']==SCIENCE
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for name,pin in manifest['files'].items():
            b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        aliases=manifest['exact_recovered_provider_members_retained_once'];assert len(aliases)==2344
        old=blob('d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048','integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip')
        assert H(old)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
        with zipfile.ZipFile(io.BytesIO(old)) as provider:
            for name,pin in aliases.items():
                assert pin['data']=='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048'
                b=provider.read(pin['member']);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==47962712952 and run['head_sha']==SCIENCE
        assert run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4
        for job in jobs:assert job['status']=='completed' and job['conclusion']=='success'
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        from read_http import read
        for item in metadata:
            assert item['workflow_run']['head_sha']==SCIENCE and item['workflow_run']['id']==47962712952
            b=z.read('audit/'+str(item['id'])+'.zip');assert H(b)==item['digest'].removeprefix('sha256:')
            reports.append(read(b,SCIENCE))
        for opt in ('O0','O2'):
            q=json.loads(z.read('local/'+opt+'/qtop-v2/RESULT.json'))
            assert q['status']=='ACTUAL_ORIGINAL_DAILY_METEO_WATER_COUPLED_ENERGY_AND_MANAGED_ROLLBACK_LOCAL_PASS'
            assert len(q['positive'])==6 and len(q['negative'])==5 and len(q['default_parent_preservation'])==8
        original=z.read('local/O2/native/rejected-diagnostics/original/donor.stdout')
        assert b'ENERGY16_REJECTED_SURFACE 103' in original and b'6.18489905557934039E-016' in original
        assert not z.read('local/O2/native/full/daily.jsonl')
        docs=json.loads(z.read('audit/DOCS_RESULT.json'));assert docs['status']=='ACTUAL_CURRENT_DOCUMENTATION_SOURCE_CHECK_AND_MKDOCS_STRICT_PASS' and docs['actual_source']==SCIENCE
    result=dict(status='ACTUAL_CURRENT_METEO_WATER_COMPLETE_BARE_SOIL_ENERGY_SOURCE_AND_ORIGINAL_FOUR_HOST_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
      baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=47962712952,
      raw_data=DATA,raw_sha256=H(raw),raw_members_verified=len(manifest['files']),old_provider_members_verified=len(aliases),reports=reports,
      original_q1_native_refusal_and_source_role_preserved=True,all_mass_and_energy_limits_unchanged=True,
      B1_E08_E15_kernels_default_release_native_schemas_and_closed_owners_preserved=True,
      model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
