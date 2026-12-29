"""Composed current source/phase/ABI owner, without closed-owner HEAD replay."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d'
SCIENCE='89577f93a89fe32bad5ba3745eb07110f31d9fd1'
DATA='5b1323f59954b420dba30283f179d4cae178285b'
DOCUMENTED='2b66032634f3226f587c90349055d654151d39bc'
SEAL='b8cfe82e908b62171e33f477978747276ebfda20'
PREFIX='integration/nomacro-energy18/';SELF='tests/nomacro_energy18/verify.py'
FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy18/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy18/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy18.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy18.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy18/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy18/verify.py'
        spec=importlib.util.spec_from_file_location('energy18_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')};H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
    s=importlib.util.spec_from_file_location('owner_snow18_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    render=load('render_snow');expected,proof=render.generate();assert blob('HEAD',render.TARGET)==expected==blob(SCIENCE,render.TARGET)
    assert json.loads(blob('HEAD',PREFIX+'SNOW_SOURCE_INVERSE_V1.json'))==proof
    docs=json.loads(blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json'));assert docs['baseline']==BASE and len(docs['files'])==3
    assert blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'DOC_SOURCE_INVERSES_V1.json')
    for raw,header in old.items():
        name=raw.decode()
        if name==render.TARGET:continue
        if name==FCI:
            t=blob('HEAD',name).decode();assert t.count(HOOK)==t.count(ARTIFACT)==1
            assert t.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
        elif name==PUBLICATION:
            t=blob('HEAD',name).decode();assert t.count(PUBLICATION_HOOK)==1 and t.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
        elif name in docs['files']:
            pin=docs['files'][name];before=blob(BASE,name);after=blob('HEAD',name);assert H(before)==pin['original_sha256'] and H(after)==pin['target_sha256'] and after==blob(DOCUMENTED,name)
            restored=after.decode().splitlines(keepends=True)
            for edit in reversed(pin['edits']):
                i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
            assert ''.join(restored).encode()==before
        else:assert current.get(raw)==header,('Undeclared predecessor change',name)
    allowed={'.github/workflows/nomacro-energy18.yml','src/process/mod_snow_phase_energy18.f90'}
    for raw in set(current)-set(old):
        name=raw.decode();assert name in allowed or name.startswith(('tests/nomacro_energy18/',PREFIX)),name
    for name in ['src/process/mod_snow_phase_energy18.f90','.github/workflows/nomacro-energy18.yml',*['tests/nomacro_energy18/'+n for n in ('run.py','driver.f90','reference_abi.py','render_snow.py','source.py','portable.py')]]:
        assert blob('HEAD',name)==blob(SCIENCE,name),name
    return True
def publication_dependencies_unchanged():preservation();return True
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
    parent=load('source').predecessor();custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));raw=blob(DATA,PREFIX+'RAW/ENERGY18_RAW_V1.zip')
    assert H(raw)==custody['sha256']=='40951fcc8f03a33ec3e2f06c2e2ccf0d6d2b259965b65259b69d47c23e48776b' and custody['original_scientific_source']==SCIENCE
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
        for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
        method=z.read('method/read_http.py');assert method.replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy18/read_http.py')
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==47994071664 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        reader=load('read_http')
        for a in metadata:
            assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==SCIENCE
            body=z.read('audit/'+str(a['id'])+'.zip');assert H(body)==a['digest'].removeprefix('sha256:')
            reports.append(reader.read(body,SCIENCE))
        note=json.loads(z.read('audit/READER_INITIAL_COMPILER_PIN_REFUSAL.json'));assert note['no_precompiled_providers_reused'] and note['no_cross_compiler_binary_ABI_claim'] and note['compiler_or_model_replays']==0
        local=mf['local_checkpoint'];old=blob(local['data'],local['path']);assert H(old)==local['sha256']=='d5af31d4e4632162695cc3b343e10b9deedc5f17a14f033c1a79f7c8cab1c851'
        with zipfile.ZipFile(io.BytesIO(old)) as zz:
            assert zz.testzip() is None;lm=json.loads(zz.read('MANIFEST.json'))
            for n,pin in lm['files'].items():assert H(zz.read(n))==pin['sha256'] and len(zz.read(n))==pin['bytes']
            assert b'undefined reference' in zz.read('local/O0/reference-v1/baseline/baseline-link.stderr')
            witness=json.loads(zz.read('audit/LOCAL_WITNESS.json'));assert witness['status']=='CURRENT_FULL_RESULT_DRIVER_AND_UNCHANGED_ACTUAL_ORIGINAL_ABI_PROOF_LOCAL_O0_O2_PASS'
            assert json.loads(zz.read('audit/SOURCE_PROVENANCE_REPAIR.json'))['actual_compiled_source']=='788e06493fe0acc8c19edfa510d8ee6ab3dfdb52'
    result=dict(status='ACTUAL_CURRENT_SNOW_PHASE_CALORIC_ORIGINAL_OPERATIONS_AND_OLD_COMPILED_ABI_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=47994071664,raw_data=DATA,raw_sha256=H(raw),reports=reports,actual_predecessor_custody=parent,default_numerical_body_and_old_public_layouts_preserved=True,E13_and_E17_thermal_sources_literal=True,source_and_reader_negative_roles_preserved=True,no_cross_compiler_binary_ABI_claim=True,compiler_executions=0,model_executions=0,whole_snow_application_qualified=False,phase_equilibrium_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.parent.mkdir(exist_ok=True,parents=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
