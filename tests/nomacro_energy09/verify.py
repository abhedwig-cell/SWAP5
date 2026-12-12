"""Genuine current source owner; closed Energy08 and release owners stay historical."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='d56e57b62c218df6970e6278a3e38158d3a899a8'
SCIENCE='8f0b7064f9246fb131e9e1deab92b120eb88175c'
DATA='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048'
SEAL='c5d33cb5bab28e2e200a69d39bd58219b5d06842'
PREFIX='integration/nomacro-energy09/'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy09/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy09/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy09.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy09.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy09/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy09/verify.py'
        spec=importlib.util.spec_from_file_location('energy09_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
SELF='tests/nomacro_energy09/verify.py'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}


def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    old,current=tree(BASE),tree('HEAD')
    for raw,header in old.items():
        name=raw.decode()
        if name==FCI:
            text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1
            assert text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
        elif name==PUBLICATION:
            text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1
            assert text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
        else:assert current.get(raw)==header,('Predecessor source changed',name)
    for raw in set(current)-set(old):
        name=raw.decode();assert name.startswith(('app/soil_energy09/','tests/nomacro_energy09/',PREFIX)) or name=='.github/workflows/nomacro-energy09.yml',name
    for name in ('ledger.py','transactions.py'):
        path='app/soil_energy09/'+name;assert blob('HEAD',path)==blob(SCIENCE,path)
    assert not git('diff',BASE,'HEAD','--','src','app/soil_energy08','reference','tools')
    return True


def publication_dependencies_unchanged():
    preservation()
    assert not git('diff',BASE,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq')
    return True


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();preservation()
    assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD')
    old,current=tree(SEAL),tree('HEAD');assert set(old)-{n.encode() for n in METADATA}==set(current)-{n.encode() for n in METADATA}
    for raw,row in current.items():
        name=raw.decode()
        if name in METADATA:continue
        if name==SELF:
            normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
        else:assert old[raw]==row,('Sealed source changed',name)
    # Read the accepted predecessor's actual metadata C/S/M proof. Its previous
    # owners are neither rerun on another HEAD nor projected onto this tree.
    prior=blob('f4ad46870a2c9275a4512ee8149a9afbd557078c','integration/nomacro-energy08/AUDIT/ENERGY08_METADATA_SCOPE_V1.zip')
    assert H(prior)=='9f7c43630bad020dfd166a264749d22e5bb484208c58bf317e85ba57cc31a741'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for n in ('C','S','M'):
            q=json.loads(z.read('ENERGY08_METADATA_'+n+'_SCOPE.json'));assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS'
        assert q['actual_head']==BASE and q['model_executions']==0
    raw=blob(DATA,PREFIX+'RAW/ENERGY09_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
    assert len(raw)==custody['bytes'] and custody['original_source']==SCIENCE
    a.output.parent.mkdir(parents=True,exist_ok=True);work=a.output.parent/'energy09-independent-read';work.mkdir(exist_ok=False)
    from read_http import read
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;manifest=json.loads(z.read('MANIFEST.json'))
        assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for n,pin in manifest['files'].items():
            body=z.read(n);assert len(body)==pin['bytes'] and H(body)==pin['sha256']
        for name,sha in [('UBUNTU_HTTP_16086109740.zip','e5d268b5409336e6ddff55d82f433890def3f84ce0d3207b21f4526c81246f5e'),('WINDOWS_HTTP_16087314165.zip','06e23d49551a68d03ab28d6050bc73d3bd078fa0a90d070be0d07e0a639904e1')]:
            body=z.read('audit/'+name);assert H(body)==sha;path=work/name;path.write_bytes(body);reports.append(read(path,work/(name+'-read')))
        for opt in ('O0','O2'):
            q=json.loads(z.read('local/'+opt+'/process/RESULT.json'));assert q['status']=='REAL_GUARDED_ENERGY_PROCESS_AND_DURABLE_NATIVE_PASS' and q['opt']==opt
            q=json.loads(z.read('audit/local-'+opt+'-independent/RESULT.json'));assert q['status']=='LOCAL_RAW_NATIVE_AND_INDEPENDENT_CUMULATIVE_ACCEPTANCE_PASS'
        q=json.loads(z.read('audit/four-host-v2/RESULT.json'));assert len(q['contexts'])==4
        for c in q['contexts']:assert len(c['negatives'])==12 and c['exact_cold_ledger'] and c['exact_independent_reference_residual']
    result=dict(status='CURRENT_SOURCE_AND_INDEPENDENT_CUMULATIVE_ACCEPTANCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),predecessor=BASE,whole_predecessor_literal_after_two_dispatch_inverses=True,physics_and_original_B1_unchanged=True,source_or_HEAD_projected=False,original_science_source=SCIENCE,data_commit=DATA,all_raw_members_read_back=len(manifest['files']),independent_original_HTTP_reports=reports,model_executions=0,compiler_executions=0,canonical_admitted=False,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':main()
