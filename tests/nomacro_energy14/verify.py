"""Actual composed source owner for managed original thermal rollback.

Old closed owners are preserved literally and never run at this new HEAD.
Only original raw observation readers run here; no compiler or physics calls.
"""
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='fba8b98a8e087e61bacd9a4a8609f323e37b7367'
SCIENCE='bef16c44d492e815bb5de30e93453f67d72b543f'
DATA='4a0759e3a68bd2a92aa5247ddeacc47ca0a55a18'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy14/'
SELF='tests/nomacro_energy14/verify.py'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy14/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy14/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy14.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy14.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy14/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy14/verify.py'
        spec=importlib.util.spec_from_file_location('energy14_current_scope',path)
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
    inverses=json.loads(blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json'))
    assert blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json')==blob(SCIENCE,PREFIX+'SOURCE_INVERSES_V1.json')
    assert inverses['baseline']==BASE and set(inverses['files'])=={'app/soil_energy08/original_temperature.f90'}
    docs=json.loads(blob('HEAD',PREFIX+'DOC_INVERSES_V1.json'));assert docs['baseline']==BASE
    assert set(docs['files'])=={'docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
    for raw,header in old.items():
        name=raw.decode()
        if name==FCI:
            text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1
            assert text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
        elif name==PUBLICATION:
            text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1
            assert text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
        elif name in docs['files']:
            pin=docs['files'][name];actual=blob('HEAD',name);original=blob(BASE,name)
            assert H(actual)==pin['target_sha256'] and H(original)==pin['original_sha256']
            assert actual.decode().count(pin['after_prefix']+pin['added'])==1
            assert actual.decode().replace(pin['after_prefix']+pin['added'],pin['after_prefix'],1)==original.decode()
        elif name in inverses['files']:
            pin=inverses['files'][name];actual=blob('HEAD',name);original=blob(BASE,name)
            assert actual==blob(SCIENCE,name) and H(actual)==pin['target_sha256'] and H(original)==pin['original_sha256']
            restored=actual.decode().splitlines(keepends=True)
            for edit in reversed(pin['edits']):
                i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
            assert ''.join(restored).encode()==original
        else:assert current.get(raw)==header,('Undeclared predecessor change',name)
    for raw in set(current)-set(old):
        name=raw.decode();assert name.startswith(('tests/nomacro_energy14/',PREFIX)) or name=='.github/workflows/nomacro-energy14.yml',name
    for name in ('.github/workflows/nomacro-energy14.yml','tests/nomacro_energy14/build.py',
      'tests/nomacro_energy14/run.py','tests/nomacro_energy14/driver.f90','tests/nomacro_energy14/source.py'):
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
    # Actual predecessor metadata scopes qualify unchanged leaves. Do not replay
    # the closed Energy13 owner at a HEAD with this different adapter.
    prior=blob('ff337c71d3f5a7a18058aef400c116c5d4ab6ede','integration/nomacro-energy13/AUDIT/ENERGY13_METADATA_SCOPE_V1.zip')
    assert H(prior)=='40aee8c931332488c88e5219c7257909b63760ce6c4790657de4180f1d9b42ca'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for label in ('C','S','M'):
            q=json.loads(z.read('METADATA_'+label+'_SCOPE.json'))
            assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS' and q['model_executions']==q['compiler_executions']==0
        assert q['actual_head']==BASE and q['actual_final_code']=='8ffa3bc5e6db8fa9fc8ea6865ce853911716c2a0'
    raw=blob(DATA,PREFIX+'RAW/ENERGY14_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='249fc5a968c33db94af6702038e31f95e73b759a408d530115f84721e69023f0'
    assert len(raw)==custody['bytes']==15580047 and custody['original_source']==SCIENCE
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for name,pin in manifest['files'].items():
            b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        dependencies=manifest['exact_recovered_dependencies_retained_once'];assert len(dependencies)==562
        dependency=blob('d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048','integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip')
        assert H(dependency)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
        with zipfile.ZipFile(io.BytesIO(dependency)) as old:
            for name,pin in dependencies.items():
                assert pin['data']=='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048'
                b=old.read(pin['member']);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==47937492454 and run['head_sha']==SCIENCE
        assert run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4
        for job in jobs:assert job['status']=='completed' and job['conclusion']=='success'
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        from read_http import read,OLD_DATA,OLD_RAW,OLD_SHA
        old_raw=blob(OLD_DATA,OLD_RAW);assert H(old_raw)==OLD_SHA
        for item in metadata:
            assert item['workflow_run']['head_sha']==SCIENCE and item['workflow_run']['id']==47937492454
            b=z.read('audit/'+str(item['id'])+'.zip');assert H(b)==item['digest'].removeprefix('sha256:')
            reports.append(read(b,SCIENCE,old_raw))
        for opt in ('O0','O2'):
            q=json.loads(z.read('local/'+opt+'/RESULT.json'));assert q['status']=='ACTUAL_ORIGINAL_THERMAL_MUTATION_MANAGED_REFUSAL_EXACT_RESTORE_RETRY_AND_PARENT_PRESERVATION_PASS'
            assert len(q['successful_parent_boundaries'])==10 and len(q['disabled_original_B1_boundaries'])==8 and len(q['actual_refusals'])==7
            assert 'warm bottom' in q['original_failed_cold_fixture_role']
            failed='local/'+opt+'/refuse-3-2-cold-post-solve/'
            assert b'expected real post-solve negative-liquid-domain refusal' in z.read(failed+'stderr')
            assert z.read(failed+'energy08-trace.txt').count(b'ENERGY08_STEP')==2
            assert z.read('local/'+opt+'/LINK_V1_ORIGINAL.json')
    result=dict(status='ACTUAL_CURRENT_THERMAL_ROLLBACK_SOURCE_AND_ORIGINAL_FOUR_HOST_EVIDENCE_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
      baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=47937492454,raw_data=DATA,
      raw_sha256=H(raw),raw_members_verified=len(manifest['files']),old_dependency_members_verified=len(dependencies),
      reports=reports,B1_energy_kernels_default_release_native_schemas_and_closed_owners_preserved=True,
      original_failed_control_role_preserved=True,model_executions=0,compiler_executions=0,
      whole_SWAP_energy_qualified=False,universal_private_inner_rollback_qualified=False,
      whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
