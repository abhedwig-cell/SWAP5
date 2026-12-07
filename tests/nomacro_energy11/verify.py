"""Actual composed source owner for the separately qualified bottom-temperature boundary."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='89a1069f4df86b2d0503237491eb17c3a93d7ab7'
SCIENCE='5b95b145708d51d58a7e4efc881eba62e7453e76'
DATA='eab5197a7fe2c3f8872dc8f3e797e1506abbdc4d'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy11/'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy11/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy11/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy11.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy11.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy11/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy11/verify.py'
        spec=importlib.util.spec_from_file_location('energy11_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
SELF='tests/nomacro_energy11/verify.py'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}


def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    inverse=PREFIX+'SOURCE_INVERSES_V1.json';raw=blob('HEAD',inverse);assert raw==blob(SCIENCE,inverse)
    q=json.loads(raw);assert q['baseline']==BASE and set(q['files'])=={'app/soil_energy08/original_project.py','app/soil_energy08/original_temperature.f90','src/process/mod_restricted_soil_temperature.f90'}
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
        name=raw.decode();assert name.startswith(('tests/nomacro_energy11/',PREFIX)) or name=='.github/workflows/nomacro-energy11.yml',name
    assert not git('diff',BASE,'HEAD','--','reference','app/hybrid_water','app/soil_energy09','tools')
    return True


def publication_dependencies_unchanged():
    preservation()
    assert not git('diff',BASE,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq')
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
    prior=blob('18a0139b56b2d71d033a5d24ff4aae5d3bea8b6f','integration/nomacro-energy10/AUDIT/ENERGY10_METADATA_SCOPE_V1.zip')
    assert H(prior)=='10d0716fab720e9019cbcec905e548591b1f5749e23db85f01506dd2111aadf5'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for n in ('C','S','M'):
            q=json.loads(z.read('METADATA_'+n+'_SCOPE.json'));assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS'
        assert q['actual_head']==BASE and q['actual_final_code']=='e8af789163e171afd89348fc47d722986ed8dfc8' and q['model_executions']==0
    raw=blob(DATA,PREFIX+'RAW/ENERGY11_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='d50b31dddeaaee0d72e670a546f15b44897f5e9c551986b6956273879276d5ed' and len(raw)==custody['bytes'] and custody['original_source']==SCIENCE
    a.output.parent.mkdir(parents=True,exist_ok=True);work=a.output.parent/'energy11-independent-read';work.mkdir(exist_ok=False)
    from read_http import read
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for n,pin in manifest['files'].items():
            b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        for row in metadata:
            assert row['workflow_run']['head_sha']==SCIENCE and row['workflow_run']['id']==47905479212
            name=str(row['id'])+'.zip';b=z.read('audit/'+name);sha=row['digest'].removeprefix('sha256:');assert H(b)==sha
            path=work/name;path.write_bytes(b);reports.append(read(path,work/(name+'-read'),SCIENCE,sha))
        for n in ['local/O0/qualification/application/RESULT.json','local/O2/qualification/application/RESULT.json']:
            q=json.loads(z.read(n));assert q['status']=='REAL_BOTTOM_TEMPERATURE_NODAL_FULL_ENERGY_NATIVE_AND_CUMULATIVE_PASS'
        for opt in ('O0','O2'):
            q=json.loads(z.read('local/'+opt+'/qualification/application/RESULT.json'));events={e['name']:e['result'] for e in q['events']}
            assert events['changed_active_TBOT_input_refused_before_worker']['model_executions']==0
            m=json.loads(z.read('local/'+opt+'/qualification/material/RESULT.json'));assert m['status']=='REAL_MATERIAL_INTERFACE_INDEPENDENT_ORACLE_AND_ATOMIC_REFUSAL_PASS' and m['production_modules']==5
    result=dict(status='CURRENT_SOURCE_AND_INDEPENDENT_FOUR_HOST_BOTTOM_TEMPERATURE_ENERGY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),predecessor=BASE,whole_predecessor_literal_after_exact_application_and_two_dispatch_inverses=True,old_B1_reference_hybrid_cumulative_guard_and_old_material_equations_literal=True,source_or_HEAD_projected=False,original_science_source=SCIENCE,data_commit=DATA,all_raw_members_read_back=len(manifest['files']),independent_original_HTTP_reports=reports,model_executions=0,compiler_executions=0,canonical_admitted=False,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':main()
