"""Composed current source owner: exact predecessor tree and bounded phase proof.

No old closed owner is evaluated at a new HEAD. No compiler/model executions.
"""
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='7d8363ca1340fddb7942b82f28127fee7cc0f2db'
SCIENCE='eb3c313e848612db22fd87c590d84931852c3165'
DATA='e3a5079dbd13a19a52d898504ad2f7c17e3a6123'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy13/'
SELF='tests/nomacro_energy13/verify.py'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy13/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy13/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy13.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy13.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy13/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy13/verify.py'
        spec=importlib.util.spec_from_file_location('energy13_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):
    return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    for raw,header in old.items():
        name=raw.decode()
        if name==FCI:
            text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1
            assert text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
        elif name==PUBLICATION:
            text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1
            assert text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
        else:assert current.get(raw)==header,('Undeclared predecessor change',name)
    for raw in set(current)-set(old):
        name=raw.decode();assert name.startswith(('tests/nomacro_energy13/',PREFIX)) or name in (
          'src/process/mod_phase_energy13.f90','.github/workflows/nomacro-energy13.yml'),name
    # Exact dependency surface of the actual original science producer.
    for path in ('src/process/mod_phase_energy13.f90','.github/workflows/nomacro-energy13.yml',
      'tests/nomacro_energy13/driver.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py',
      'tests/nomacro_energy13/reuse.py','tests/nomacro_energy13/source.py'):
        assert blob('HEAD',path)==blob(SCIENCE,path),path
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
    # Read actual predecessor metadata C/S/M scope, not its owner at this HEAD.
    prior=blob('bb1febd74e075828b08f6d633376704552da896d','integration/nomacro-energy12/AUDIT/ENERGY12_METADATA_SCOPE_V1.zip')
    assert H(prior)=='09bf65c6617af45cc948cdc9d3d9cd2ec18c5447a0e8f5de107807d4fa1693ae'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for name in ('C','S','M'):
            q=json.loads(z.read('METADATA_'+name+'_SCOPE.json'))
            assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS' and q['model_executions']==0
        assert q['actual_head']==BASE and q['actual_final_code']=='ff450c2fff048aa53ccd8d06aa3e25f9b7064ba1'
    raw=blob(DATA,PREFIX+'RAW/ENERGY13_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='2f27979b0d73c90a1db34fc72ca9d37bcbd32ab0c1937d420575efce32f10e4f'
    assert len(raw)==custody['bytes']==4392094 and custody['original_source']==SCIENCE
    output.parent.mkdir(exist_ok=True,parents=True)
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for name,pin in manifest['files'].items():
            b=z.read(name);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==47927543208 and run['head_sha']==SCIENCE
        assert run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4
        for job in jobs:assert job['status']=='completed' and job['conclusion']=='success'
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        from read_http import read
        from reuse import DATA as OLD_DATA,RAW as OLD_RAW,RAW_SHA
        old_raw=blob(OLD_DATA,OLD_RAW);assert H(old_raw)==RAW_SHA
        for item in metadata:
            assert item['workflow_run']['head_sha']==SCIENCE and item['workflow_run']['id']==47927543208
            b=z.read('audit/'+str(item['id'])+'.zip');assert H(b)==item['digest'].removeprefix('sha256:')
            reports.append(read(b,SCIENCE,old_raw))
        for opt in ('O0','O2'):
            q=json.loads(z.read('local/'+opt+'/RESULT.json'));assert q['status']=='LOCAL_COMPONENT_PASS'
            assert len(q['successes'])==27 and len(q['refusals'])==26
            q=json.loads(z.read('local/'+opt+'/additional/RESULT.json'));assert len(q['results'])==3
            q=json.loads(z.read('local/'+opt+'/reuse/RESULT.json'));assert q['status']=='EXACT_E12_TRAJECTORY_REUSE_PASS' and len(q['trajectories'])==48
    result=dict(status='ACTUAL_CURRENT_ADD_ONLY_PHASE_LEDGER_AND_ORIGINAL_FOUR_HOST_PROOF_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,
      original_scientific_run=47927543208,raw_data=DATA,raw_sha256=H(raw),raw_members_verified=len(manifest['files']),
      reports=reports,all_predecessor_source_reference_application_and_closed_owners_literal=True,
      compiler_executions=0,model_executions=0,old_thermal_or_historical_runs=0,
      whole_SWAP_energy_qualified=False,phase_equilibrium_qualified=False,universal_internal_rollback_qualified=False,
      scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
