"""Current composed original dry-crop owner; closed owners are literal evidence."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
BASE='87bbaa08129b64f9c419c3180a654b6a07d45069'
SCIENCE='e06ff9fa6808e061ecf3207384572b61f084fb68'
DATA='52f295aba74d31e646e382c5d035736cd709ec0c'
DOCUMENTED='9f9ff03f608012f1b1794cf729cf51e744c087ae'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy21/';SELF='tests/nomacro_energy21/verify.py'
FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy21/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy21/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy21.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy21.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy21/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy21/verify.py'
        spec=importlib.util.spec_from_file_location('energy21_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')};H=lambda b:hashlib.sha256(b).hexdigest()

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
    s=importlib.util.spec_from_file_location('energy21_owner_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    docs=json.loads(blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json'));assert docs['baseline']==BASE and len(docs['files'])==3
    assert blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'DOC_SOURCE_INVERSES_V1.json')
    for raw,header in old.items():
        name=raw.decode()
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
        else:assert current.get(raw)==header,('Undeclared actual predecessor change',name)
    for raw in set(current)-set(old):
        name=raw.decode();assert name=='.github/workflows/nomacro-energy21.yml' or name.startswith(('app/soil_energy21/','tests/nomacro_energy21/',PREFIX)),name
    frozen=[name.decode() for name in tree(SCIENCE) if name.decode().startswith('app/soil_energy21/')]
    frozen+=['.github/workflows/nomacro-energy21.yml',*['tests/nomacro_energy21/'+n for n in ('source.py','portable.py','native.py','rollback.py')]]
    for name in frozen:assert blob('HEAD',name)==blob(SCIENCE,name),name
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
    predecessor=load('predecessor').verify();raw=blob(DATA,PREFIX+'RAW/ENERGY21_RAW_V1.zip')
    custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));assert H(raw)==custody['sha256']=='c03a6913c39b1a20402a874531d2992a8b9f35abc0a0cd68ba3e7fcf8c8069e7'
    output.parent.mkdir(exist_ok=True,parents=True);reports=[];seen=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
        for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
        assert z.read('method/read_http.py').replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy21/read_http.py')
        run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==48021560182 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
        jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        reader=load('read_http')
        for a in metadata:
            assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==SCIENCE
            body=z.read('audit/'+str(a['id'])+'.zip');sha=a['digest'].removeprefix('sha256:');assert H(body)==sha
            # Disposable read-only decompression below this owner output; never
            # a compiler invocation or a replay of an old scientific model.
            inspection=output.parent/(output.stem+'-read-'+str(a['id']))
            q=reader.read(body,a['id'],sha,inspection);assert q==json.loads(z.read('audit/READ_HTTP_'+str(a['id'])+'.json'))
            assert q['managed_refusals']==10 and q['actual_late_leaf_refusals']==2 and q['complete_native_endpoint_bytes_exact']
            assert q['observations']['full']['actual_positive_root_frames']==313
            assert a['name'].endswith('-'+q['optimization']);seen.add((q['host'],q['optimization']));reports.append(q)
        assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
        local=mf['local_checkpoint'];b=blob(local['data'],local['path']);assert H(b)==local['sha256']=='b7c894db7ff22416b9c2929cd1c60f4d527d49c8a4b94b94e52e4dbf6a80a025'
        with zipfile.ZipFile(io.BytesIO(b)) as zz:
            assert zz.testzip() is None;lm=json.loads(zz.read('MANIFEST.json'))
            for n,pin in lm['files'].items():assert len(zz.read(n))==pin['bytes'] and H(zz.read(n))==pin['sha256']
            r=json.loads(zz.read('local/O2/v6/rollback-v1/RESULT.json'));assert r['managed_refusals']==10 and r['late_leaf_refusals']==2 and r['production_source_recompiles']==r['original_legacy_compiles']==0
            roles=json.loads(zz.read('SCIENTIFIC_ROLES.json'));assert set(roles)=={'v1','v2','v3','v4','v5','v6'}
    result=dict(status='ACTUAL_CURRENT_ORIGINAL_DRY_SIMPLE_CROP_COMPLETE_ENERGY_POST_B1_THERMAL_ROLLBACK_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=48021560182,raw_data=DATA,raw_sha256=H(raw),reports=reports,actual_predecessor_custody=predecessor,qualified_for_declared_original_dry_simple_crop_model=True,original_default_release_and_B1_source_unchanged=True,old_scientific_owners_literal=True,actual_original_qrot_and_qrosum_owned=True,actual_final_soil_root_donor_owned=True,full_external_ledger_independent_of_closing_residuals=True,complete_native_cold_exact_within_each_host=True,no_cross_host_binary_ABI_claim=True,compiler_executions=0,model_executions=0,whole_crop_application_energy_qualified=False,whole_snow_energy_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
