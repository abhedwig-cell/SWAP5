"""Verify actual producer source, controller, original SDK and workflow custody."""
import hashlib,io,json,tarfile,zipfile
from implicit_ria12_noheat_source_inverse import R,git
from implicit_ria12_source_text import attributes,indexed_text

SHA=lambda value:hashlib.sha256(value).hexdigest()
blob=lambda value:hashlib.sha1(b'blob '+str(len(value)).encode()+b'\0'+value).hexdigest()
WORKFLOW='.github/workflows/nomacro-implicit-ria12-noheat-state21-ubuntu.yml'


def source(store,stack,producer,prefix='source'):
    expected={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in git('ls-tree','-r',producer).decode().splitlines()}
    record=json.loads(store.get(prefix+'/RESULT.json'));raw=store.get(prefix+'/actual-producer-source.zip')
    assert record['producer_head']==producer and len(raw)==record['bytes'] and SHA(raw)==record['sha256']
    z=stack.enter_context(zipfile.ZipFile(io.BytesIO(raw)));absent={n for n,v in record['members'].items() if v.get('checkout')=='ABSENT'}
    assert all(n.startswith('reference/swap-4.3.1/') for n in absent)
    assert set(z.namelist())==set(record['members'])-absent and len(z.namelist())==len(set(z.namelist()))
    pending=[]
    for name,item in record['members'].items():
        if name in absent:assert item==dict(git_blob=expected[name],checkout='ABSENT');continue
        value=z.read(name);assert len(value)==item['bytes'] and SHA(value)==item['sha256'] and item['git_blob']==expected[name]
        if blob(value)!=expected[name]:pending.append((name,value,expected[name]))
    attrs,_=attributes(R,[name for name,_,_ in pending])
    for name,value,digest in pending:indexed_text(value,name,digest,attrs[name])
    return dict(actual_producer=producer,source_archive_sha256=SHA(raw),source_members=len(z.namelist()),absent_reference_members=len(absent),original_raw_source_bytes_preserved=True)


def portable(store,stack,producer):
    result=source(store,stack,producer)
    expected_tree={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in git('ls-tree','-r',producer).decode().splitlines()}
    captured=json.loads(store.get('controller-source.json'));raw=store.get('controller-source.tar')
    assert captured['producer_head']==producer and SHA(raw)==captured['sha256'] and len(raw)==captured['bytes']
    archive=stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)));members=archive.getmembers()
    assert len(members)==len(captured['members']) and {v.name for v in members}==set(captured['members'])
    for item in members:
        assert item.isfile();value=archive.extractfile(item).read();expected=captured['members'][item.name]
        assert len(value)==expected['bytes'] and SHA(value)==expected['sha256'] and blob(value)==expected['git_blob']
        assert expected_tree[item.name]==expected['git_blob']
    workflow=store.get('actual-workflow.yml');assert workflow==git('show',producer+':'+WORKFLOW)
    assert store.get('actual-workflow-git-blob.txt').decode().strip()==blob(workflow)
    prepared=json.loads(store.get('original-provider/PREPARED.json'))
    assert prepared['status']=='SOURCE_PROVIDER_READY_NO_MODEL_EXECUTED' and prepared['original_model_executions']==prepared['active_macro_executions']==0
    assert prepared['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    for name,digest in prepared['provider_files'].items():assert SHA(store.get('original-provider/'+name))==digest
    assert store.get('actual-compiler.txt') and store.get('actual-compiler-sha256.txt')
    result.update(controller_members=len(members),controller_archive_sha256=SHA(raw),actual_original_provider_files=len(prepared['provider_files']),actual_toolchain=prepared['toolchain'])
    return result
