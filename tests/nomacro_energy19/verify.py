"""Composed current source/canopy/ABI owner, without closed-owner HEAD replay."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='bdd2eb5179b67fb511989d2b2fbab91e099b26d9'
SCIENCE='930cedfbecbe5e3c9998df853f30d0e572ccc4cb'
DATA='22af67fea121952232345ff73d3be03fc79fc563'
DOCUMENTED='43ad5b9265e465bd5fd53b88ec2a6380a03d5935'
SEAL='741a3c43a9169868882cc17525bcf17093379b3a'
PREFIX='integration/nomacro-energy19/';SELF='tests/nomacro_energy19/verify.py'
FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy19/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy19/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy19.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy19.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy19/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy19/verify.py'
        spec=importlib.util.spec_from_file_location('energy19_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')};H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
    s=importlib.util.spec_from_file_location('owner_canopy19_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    render=load('render_pmdirect');expected,proof=render.render();assert blob('HEAD',render.PATH)==expected==blob(SCIENCE,render.PATH)
    assert json.loads(blob('HEAD',PREFIX+'PM_SOURCE_INVERSE_V1.json'))==proof
    docs=json.loads(blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json'));assert docs['baseline']==BASE and len(docs['files'])==3
    assert blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'DOC_SOURCE_INVERSES_V1.json')
    for raw,header in old.items():
        name=raw.decode()
        if name==render.PATH:continue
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
    allowed={'.github/workflows/nomacro-energy19.yml','src/process/mod_dry_canopy_energy19.f90'}
    for raw in set(current)-set(old):
        name=raw.decode();assert name in allowed or name.startswith(('tests/nomacro_energy19/',PREFIX)),name
    for name in ['src/process/mod_dry_canopy_energy19.f90','.github/workflows/nomacro-energy19.yml',*['tests/nomacro_energy19/'+n for n in ('run.py','driver.f90','meteo.py','render_pmdirect.py','source.py','portable.py')]]:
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
    parent=load('source').predecessor();custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));raw=blob(DATA,PREFIX+'RAW/ENERGY19_RAW_V1.zip')
    assert H(raw)==custody['sha256']=='7adfd4b26bbb9e71bca317de3d6880874c3f1b49bc8fac26a312e009de50f587' and custody['original_scientific_source']==SCIENCE
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
        for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
        assert z.read('method/read_http.py').replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy19/read_http.py')
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==48003367596 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        reader=load('read_http')
        for a in metadata:
            assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==SCIENCE
            body=z.read('audit/'+str(a['id'])+'.zip');sha=a['digest'].removeprefix('sha256:');assert H(body)==sha
            q=reader.read(body,a['id'],sha)
            assert q['compiler_sha256'] in {'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
            reports.append(q)
        initial=json.loads(z.read('audit/SCI_INITIAL_SETUP_ONLY_RUN_FINAL.json'));assert initial['id']==48002647858 and initial['head_sha']=='f023bb9da6af24be7dfaa981907d931d55654a2e' and initial['conclusion']=='cancelled'
        initial_jobs=json.loads(z.read('audit/SCI_INITIAL_SETUP_ONLY_JOBS_FINAL.json'))['jobs'];assert len(initial_jobs)==4
        for j in initial_jobs:
            assert j['status']=='completed' and j['conclusion']=='cancelled'
            science=[s for s in j['steps'] if s['name']=='Actual changed components and original reference'];assert len(science)==1 and science[0]['conclusion']=='skipped'
            assert 'audit/SCI_INITIAL_SETUP_JOB_'+str(j['id'])+'.log' in z.namelist()
        local=mf['local_checkpoint'];old=blob(local['data'],local['path']);assert H(old)==local['sha256']=='c19174b2664c472c491234a508f3aa0a79ec2ef2673b2fd8d06bb5c616c6aae8'
        with zipfile.ZipFile(io.BytesIO(old)) as zz:
            assert zz.testzip() is None;lm=json.loads(zz.read('MANIFEST.json'))
            for n,pin in lm['files'].items():assert H(zz.read(n))==pin['sha256'] and len(zz.read(n))==pin['bytes']
            for opt in ('O0','O2'):
                q=json.loads(zz.read('local/'+opt+'/meteo-v1/INDEPENDENT_RECOVERY_RESULT.json'));assert q['compiler_executions_by_recovery']==q['model_executions_by_recovery']==0 and q['original_comparisons']==5
                assert 'zero shortwave' in q['complete_initial_reader_failure_preserved']
    result=dict(status='ACTUAL_CURRENT_CANOPY_PARTITION_ORIGINAL_PENMAN_OLD_ABI_AND_DRY_LEAF_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=48003367596,raw_data=DATA,raw_sha256=H(raw),reports=reports,actual_predecessor_custody=parent,old_public_layouts_signatures_and_ET_statements_literal=True,E17_thermal_and_E18_snow_sources_literal=True,source_and_reader_negative_roles_preserved=True,no_cross_compiler_binary_ABI_claim=True,compiler_executions=0,model_executions=0,whole_crop_energy_qualified=False,whole_snow_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
    output.parent.mkdir(exist_ok=True,parents=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
