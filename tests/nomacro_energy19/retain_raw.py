"""Retain original four-host snow HTTPs once; reuse accepted local checkpoint."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
    audit=work/'energy19-canopy-contract-v1';source=git('rev-parse','HEAD').decode().strip();parent='78dc9b7a336e6027f2bdead753b992cb0a290ea8'
    old=git('cat-file','blob',parent+':integration/nomacro-energy19/RAW/ENERGY19_LOCAL_CHECKPOINT01.zip');assert H(old)=='c19174b2664c472c491234a508f3aa0a79ec2ef2673b2fd8d06bb5c616c6aae8'
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
    run=json.loads((audit/'SCI_RUN_FINAL.json').read_bytes());jobs=json.loads((audit/'SCI_JOBS_FINAL.json').read_bytes())['jobs'];metadata=json.loads((audit/'SCI_HTTP_METADATA_FINAL.json').read_bytes())['artifacts']
    assert run['id']==48003367596 and run['head_sha']=='930cedfbecbe5e3c9998df853f30d0e572ccc4cb' and run['status']=='completed' and run['conclusion']=='success'
    assert len(jobs)==len(metadata)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
    members={}
    for path in audit.iterdir():
        if path.is_file() and not path.name.startswith('download-'):members['audit/'+path.name]=path.read_bytes()
    for path in (ROOT/'tests/nomacro_energy19').iterdir():
        if path.is_file():members['method/'+path.name]=path.read_bytes()
    for a in metadata:
        aid=a['id'];assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==run['head_sha']
        assert H(members['audit/'+str(aid)+'.zip'])==a['digest'].removeprefix('sha256:')
        q=json.loads(members['audit/READ_HTTP_'+str(aid)+'.json']);assert q['status']=='INDEPENDENT_ORIGINAL_NATIVE_CANOPY_PARTITION_ABI_AND_LEAF_HTTP_PASS' and q['actual_scientific_source']==run['head_sha']
    manifest=dict(schema='SWAP5_ENERGY19_ORIGINAL_NATIVE_RAW_V1',retention_source=source,original_scientific_source=run['head_sha'],original_scientific_run=run['id'],local_checkpoint=dict(data=parent,path='integration/nomacro-energy19/RAW/ENERGY19_LOCAL_CHECKPOINT01.zip',sha256=H(old),all_member_bytes_verified=True),files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},no_completed_original_project_period_replayed=True,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();assert len(body)<20*1024**2
    custody=dict(schema='SWAP5_ENERGY19_NATIVE_RAW_CUSTODY_V1',sha256=H(body),bytes=len(body),members=len(members),original_scientific_source=run['head_sha'],original_scientific_run=run['id'],local_checkpoint=manifest['local_checkpoint'],whole_SWAP_energy_qualified=False)
    spec=importlib.util.spec_from_file_location('canopy19_data_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    prefix='integration/nomacro-energy19/';stage=writer.put_files(parent,{prefix+'RAW/ENERGY19_RAW_V1.zip':body,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy19-raw-staging','Stage original native canopy ownership and old public ABI artifacts')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain original four-host canopy partition and dry leaf evidence and inherited local negative roles').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY19_RAW_V1.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
    git('update-ref','refs/heads/codex/nomacro-energy19-data01',commit,parent);result=dict(data_commit=commit,**custody)
    (audit/'RAW_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
