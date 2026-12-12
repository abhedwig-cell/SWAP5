"""Bind exact raw controller bytes to their actual Git producer, with real attributes."""
from pathlib import Path
import hashlib,io,json,subprocess,tarfile
R=Path(__file__).resolve().parents[2]
from implicit_ria12_source_text import attributes,indexed_text
SHA=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def controller(store,stack,producer,stem):
    raw=store.get(stem+'.tar');record=json.loads(store.get(stem+'.json'))
    assert record['producer_head']==producer and len(raw)==record['bytes'] and SHA(raw)==record['sha256']
    expected={row.split('\t',1)[1]:row.split('\t',1)[0].split()[2] for row in subprocess.check_output(['git','ls-tree','-r',producer],cwd=R).decode().splitlines()}
    archive=stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)));members=archive.getmembers()
    assert len(members)==len({v.name for v in members})==len(record['members']) and {v.name for v in members}==set(record['members'])
    pending=[]
    for member in members:
        assert member.isfile();value=archive.extractfile(member).read();item=record['members'][member.name]
        assert len(value)==item['bytes'] and SHA(value)==item['sha256'] and item['git_blob']==expected[member.name]
        if blob(value)!=item['git_blob']:pending.append((member.name,value,item['git_blob']))
    attrs,commands=attributes(R,[n for n,_,_ in pending])
    for name,value,digest in pending:indexed_text(value,name,digest,attrs[name])
    return dict(actual_controller_producer=producer,controller_sha256=SHA(raw),controller_members=len(members),actual_attribute_commands=commands,raw_controller_bytes_normalized=False)
