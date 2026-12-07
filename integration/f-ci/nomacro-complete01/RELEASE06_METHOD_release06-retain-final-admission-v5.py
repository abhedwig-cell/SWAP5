"""Append exact original admission records to the existing scientific custody ref."""
from pathlib import Path
import hashlib,json,os,subprocess,argparse
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
P='integration/f-ci/nomacro-complete01/';REF='refs/heads/codex/nomacro-release06-data01'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args,input=None,env=None):
 return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R,input=input,env=env)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--label',required=True);args=parser.parse_args()
 head=git('rev-parse','HEAD').decode().strip();prior=git('rev-parse',REF).decode().strip()
 files={p.name:p.read_bytes() for pattern in ['RELEASE06*','release06-*.py'] for p in E.glob(pattern) if p.is_file() and p.stat().st_size>0}
 files={('RELEASE06_METHOD_'+n if n.startswith('release06-') else n):b for n,b in files.items()}
 index=E.parent/'release06-final-custody-index-v1'/('retain-'+args.label+'.index');assert not index.exists()
 env=dict(os.environ,GIT_INDEX_FILE=str(index));git('read-tree',prior,env=env)
 existing={name.decode():header.decode().split()[2] for entry in git('ls-tree','-r','-z',prior).split(b'\0') if entry for header,name in [entry.split(b'\t',1)]};updates=[]
 for name,body in sorted(files.items()):
  digest=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
  if existing.get(P+name)==digest:continue
  oid=git('hash-object','-w','--stdin',input=body).decode().strip();assert oid==digest
  updates.append(('100644 '+oid+'\t'+P+name).encode()+b'\0')
 if updates:git('update-index','-z','--index-info',input=b''.join(updates),env=env)
 tree=git('write-tree',env=env).decode().strip()
 data=git('commit-tree',tree,'-p',prior,'-p',head,input=('Retain exact RELEASE06 '+args.label+' admission, failures and original signed commit evidence\n').encode()).decode().strip()
 names=list(files);batch=git('cat-file','--batch',input=b''.join((data+':'+P+name+'\n').encode() for name in names));offset=0
 for name in names:
  end=batch.index(b'\n',offset);oid,kind,size=batch[offset:end].split();assert kind==b'blob';size=int(size);offset=end+1;assert batch[offset:offset+size]==files[name];offset+=size+1
 assert offset==len(batch)
 git('update-ref',REF,data,prior)
 receipt=dict(status='EXACT_GIT_BYTES_READ_BACK',data_commit=data,previous_data=prior,retention_source=head,original_roles_unchanged=True,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(files.items())})
 (E/('RELEASE06_FINAL_CUSTODY_'+args.label.upper()+'.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8',newline='\n');print(data)
if __name__=='__main__':main()
