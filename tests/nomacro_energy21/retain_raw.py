"""Retain actual original native E21 HTTPs; preserve local original failure roles."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def retain(work):
    audit=work/'energy21-original-canopy-contract-v1';source=git('rev-parse','HEAD').decode().strip();parent='b7a0a2ac38795bac174dd70b89ecf6e00a7440e9';prefix='integration/nomacro-energy21/'
    old=git('cat-file','blob',parent+':'+prefix+'RAW/ENERGY21_LOCAL_CHECKPOINT01.zip');assert H(old)=='b7c894db7ff22416b9c2929cd1c60f4d527d49c8a4b94b94e52e4dbf6a80a025'
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
    run=json.loads((audit/'SCI_RUN_FINAL.json').read_bytes());jobs=json.loads((audit/'SCI_JOBS_FINAL.json').read_bytes())['jobs'];artifacts=json.loads((audit/'SCI_HTTP_METADATA_FINAL.json').read_bytes())['artifacts']
    assert run['id']==48021560182 and run['head_sha']=='e06ff9fa6808e061ecf3207384572b61f084fb68' and run['status']=='completed' and run['conclusion']=='success'
    assert len(jobs)==len(artifacts)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
    members={}
    for p in audit.iterdir():
        if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
    for p in (ROOT/'tests/nomacro_energy21').iterdir():
        if p.is_file():members['method/'+p.name]=p.read_bytes()
    seen=set()
    for a in artifacts:
        assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==run['head_sha']
        aid=a['id'];assert H(members['audit/'+str(aid)+'.zip'])==a['digest'].removeprefix('sha256:')
        q=json.loads(members['audit/READ_HTTP_'+str(aid)+'.json']);assert q['status']=='INDEPENDENT_ORIGINAL_NATIVE_DRY_SIMPLE_CROP_COMPLETE_ENERGY_ROLLBACK_HTTP_PASS' and q['actual_scientific_source']==run['head_sha']
        assert q['managed_refusals']==10 and q['actual_late_leaf_refusals']==2 and q['model_executions']==q['compiler_executions']==0
        seen.add((q['host'],q['optimization']))
    assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
    manifest=dict(schema='SWAP5_ENERGY21_ORIGINAL_NATIVE_RAW_V1',retention_source=source,original_scientific_source=run['head_sha'],original_scientific_run=run['id'],local_checkpoint=dict(data=parent,path=prefix+'RAW/ENERGY21_LOCAL_CHECKPOINT01.zip',sha256=H(old),all_member_bytes_verified=True),files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},no_completed_original_project_period_replayed=True,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();assert len(body)<90*1024**2
    custody=dict(schema='SWAP5_ENERGY21_NATIVE_RAW_CUSTODY_V1',sha256=H(body),bytes=len(body),members=len(members),original_scientific_source=run['head_sha'],original_scientific_run=run['id'],local_checkpoint=manifest['local_checkpoint'],whole_SWAP_energy_qualified=False)
    spec=importlib.util.spec_from_file_location('energy21_native_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    stage=writer.put_files(parent,{prefix+'RAW/ENERGY21_RAW_V1.zip':body,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy21-raw-staging','Preserve original native dry simple-crop energy and thermal transaction HTTPs')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain original native E21 application/thermal rollback science; global scope stays NOT_QUALIFIED').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY21_RAW_V1.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
    git('update-ref','refs/heads/codex/nomacro-energy21-data01',commit,parent);result=dict(data_commit=commit,**custody);(audit/'RAW_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
