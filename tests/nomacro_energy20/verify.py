"""Composed current source/canopy/ABI owner, without closed-owner HEAD replay."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='c9684dfaa887d0761c069984b64a8f15b97749d9'
SCIENCE='3f3e5fc84a0ff6c46285146215299500bc6838e7'
DATA='bbbedeb4dff088f30931bf3e71029712f0ed28b9'
DOCUMENTED='cc4d554ed5f74b0ae3d9c6fdc4d400912eccc08a'
SEAL='94e28337ed935b19b6ff874de493f601dac8b50d'
PREFIX='integration/nomacro-energy20/';SELF='tests/nomacro_energy20/verify.py'
FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy20/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy20/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy20.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy20.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy20/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy20/verify.py'
        spec=importlib.util.spec_from_file_location('energy20_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')};H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
    s=importlib.util.spec_from_file_location('owner_coupled20_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    render=load('render_skin');expected,proof=render.render();assert blob('HEAD',render.PATH)==expected==blob(SCIENCE,render.PATH)
    assert json.loads(blob('HEAD',PREFIX+'SKIN_SOURCE_INVERSE_V1.json'))==proof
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
    allowed={'.github/workflows/nomacro-energy20.yml','src/process/mod_soil_canopy_energy20.f90'}
    for raw in set(current)-set(old):
        name=raw.decode();assert name in allowed or name.startswith(('tests/nomacro_energy20/',PREFIX)),name
    for name in ['src/process/mod_soil_canopy_energy20.f90','.github/workflows/nomacro-energy20.yml',*['tests/nomacro_energy20/'+n for n in ('run.py','driver.f90','abi.py','abi_driver.f90','fixture.f90','render_skin.py','source.py','portable.py')]]:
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
    parent=load('source').predecessor();custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));raw=blob(DATA,PREFIX+'RAW/ENERGY20_RAW_V1.zip')
    assert H(raw)==custody['sha256']=='66b27248eeeb8001c57a1e1e9fa66e6e21948a060414cd652fb30a15bb7c1237' and custody['original_scientific_source']==SCIENCE
    reports=[];seen=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
        for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
        assert z.read('method/read_http.py').replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy20/read_http.py')
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==48010614905 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        reader=load('read_http')
        for a in metadata:
            assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==SCIENCE
            body=z.read('audit/'+str(a['id'])+'.zip');sha=a['digest'].removeprefix('sha256:');assert H(body)==sha
            q=reader.read(body,a['id'],sha)
            host='Windows' if 'windows' in a['name'].lower() else 'Ubuntu'
            expected={'Windows':'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','Ubuntu':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
            assert q['compiler_sha256']==expected[host] and a['name'].endswith('-'+q['optimization'])
            assert q['positive_controls']==8 and q['refusal_controls']==12 and q['actual_late_refusals_after_real_soil']==3 and q['old_compiled_public_caller_cases']==10
            seen.add((host,q['optimization']));reports.append(q)
        assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
        local=mf['local_checkpoint'];old=blob(local['data'],local['path']);assert H(old)==local['sha256']=='deb37fb876d90779d5d9bb6690503ede83bb4c108a59be937c5cac36aa8ab56b'
        with zipfile.ZipFile(io.BytesIO(old)) as zz:
            assert zz.testzip() is None;lm=json.loads(zz.read('MANIFEST.json'))
            for n,pin in lm['files'].items():assert H(zz.read(n))==pin['sha256'] and len(zz.read(n))==pin['bytes']
            for opt in ('O0','O2'):
                q=json.loads(zz.read('local/'+opt+'/component-v1/RESULT.json'));assert q['late_refusals_after_actual_soil']==3 and q['full_input_result_retry_controls']==20
                q=json.loads(zz.read('local/'+opt+'/abi-v1/RESULT.json'));assert q['modern_production_recompiles']==0 and q['old_public_cases']==10
    result=dict(status='ACTUAL_CURRENT_COMPLETE_SOIL_SKIN_LEAF_EXTERNAL_LATE_REFUSAL_AND_OLD_ABI_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=48010614905,raw_data=DATA,raw_sha256=H(raw),reports=reports,actual_predecessor_custody=parent,one_actual_shared_soil_solve=True,internal_root_donor_is_actual_soil_candidate=True,full_external_ledger_independent_of_closing_residuals=True,old_public_layouts_signatures_and_skin_physical_body_preserved=True,E19_Penman_leaf_and_all_other_physics_literal=True,no_cross_compiler_binary_ABI_claim=True,compiler_executions=0,model_executions=0,whole_crop_application_energy_qualified=False,whole_snow_energy_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
    output.parent.mkdir(exist_ok=True,parents=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
