"""Retain exact phase evidence once in an owned Git data ref without checkout."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,input=input)
def put_files(parent,files,ref,message):
    # Recursive tree editing, no shared index or bulk evidence checkout.
    def tree_edit(tree,changes):
        entries={}
        if tree:
            for row in git('ls-tree','-z',tree).split(b'\0'):
                if row:
                    header,name=row.split(b'\t');mode,kind,oid=header.decode().split();entries[name.decode()]=(mode,kind,oid)
        groups={}
        for path,body in changes.items():
            name,sep,rest=path.partition('/')
            if sep:groups.setdefault(name,{})[rest]=body
            else:entries[name]=('100644','blob',git('hash-object','-w','--stdin',input=body).decode().strip())
        for name,group in groups.items():
            prior=entries.get(name);assert prior is None or prior[1]=='tree'
            entries[name]=('040000','tree',tree_edit(prior[2] if prior else None,group))
        payload=b''.join(f'{mode} {kind} {oid}\t{name}\0'.encode() for name,(mode,kind,oid) in sorted(entries.items()))
        return git('mktree','-z',input=payload).decode().strip()
    old=subprocess.run(['git','rev-parse','--verify',ref],cwd=ROOT,capture_output=True,text=True)
    oldoid=old.stdout.strip() if old.returncode==0 else '0'*40
    tree=tree_edit(git('rev-parse',parent+'^{tree}').decode().strip(),files)
    commit=git('commit-tree',tree,'-p',parent,'-m',message).decode().strip()
    for path,b in files.items():assert git('cat-file','blob',commit+':'+path)==b
    git('update-ref',ref,commit,oldoid);return commit

def retain(work,evidence):
    members={}
    for opt in ('O0','O2'):
        root=work/('energy13-'+opt+'-v1')
        for required in ('RESULT.json','BUILD.json','reuse/RESULT.json','additional/RESULT.json'):
            assert (root/required).is_file(),root/required
        for path in root.rglob('*'):
            if path.is_file():
                assert '__pycache__' not in path.parts
                members['local/'+opt+'/'+path.relative_to(root).as_posix()]=path.read_bytes()
    audit=work/'energy13-phase-contract-v1'
    for path in audit.iterdir():
        if path.is_file() and not path.name.startswith('download-'):
            members['audit/'+path.name]=path.read_bytes()
    for path in (ROOT/'tests/nomacro_energy13').iterdir():
        if path.suffix=='.py':members['method/'+path.name]=path.read_bytes()
    manifest=dict(schema='SWAP5_ENERGY13_ORIGINAL_RAW_V1',original_source='eb3c313e848612db22fd87c590d84931852c3165',
      scientific_run=47927543208,predecessor_raw='f8fbe82c8df0cee9f5de513f69e6e169a108428a',
      old_thermal_or_historical_runs=0,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())})
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,b in sorted(members.items()):z.writestr(name,b)
    body=buffer.getvalue();assert len(body)<95*1024**2
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None and set(z.namelist())==set(members)
        for n,b in members.items():assert z.read(n)==b
    custody=dict(schema='SWAP5_ENERGY13_RAW_CUSTODY_V1',sha256=H(body),bytes=len(body),members=len(members),
      original_source=manifest['original_source'],scientific_run=47927543208,
      prior_raw_retained_once=manifest['predecessor_raw'],old_thermal_or_historical_runs=0,
      scope='Explicit read-only phase caloric mass and energy ledger; no equilibrium or whole SWAP energy qualification')
    evidence.mkdir(exist_ok=True,parents=True);(evidence/'ENERGY13_RAW_V1.zip').write_bytes(body)
    parent=git('rev-parse','HEAD').decode().strip()
    path='integration/nomacro-energy13/'
    commit=put_files(parent,{path+'RAW/ENERGY13_RAW_V1.zip':body,path+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},
      'refs/heads/codex/nomacro-energy13-data01','Retain exact phase caloric original HTTP and local raw evidence')
    # Read actual committed bytes and every member again, not just ZIP metadata.
    actual=git('cat-file','blob',commit+':'+path+'RAW/ENERGY13_RAW_V1.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():
            b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
    result=dict(data_commit=commit,**custody);(evidence/'ENERGY13_RAW_CUSTODY.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();retain(a.work,a.evidence)
