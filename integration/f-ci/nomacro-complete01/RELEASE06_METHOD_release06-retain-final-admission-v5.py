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
 for name,body in sorted(files.items()):
  oid=git('hash-object','-w','--stdin',input=body).decode().strip();assert git('cat-file','blob',oid)==body
  git('update-index','--add','--cacheinfo','100644,'+oid+','+P+name,env=env)
 tree=git('write-tree',env=env).decode().strip()
 data=git('commit-tree',tree,'-p',prior,'-p',head,input=('Retain exact RELEASE06 '+args.label+' admission, failures and original signed commit evidence\n').encode()).decode().strip()
 for name,body in files.items():assert git('cat-file','blob',data+':'+P+name)==body
 git('update-ref',REF,data,prior)
 receipt=dict(status='EXACT_GIT_BYTES_READ_BACK',data_commit=data,previous_data=prior,retention_source=head,original_roles_unchanged=True,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(files.items())})
 (E/('RELEASE06_FINAL_CUSTODY_'+args.label.upper()+'.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8',newline='\n');print(data)
if __name__=='__main__':main()
