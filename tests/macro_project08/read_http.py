"""Read every member of one original immutable Ubuntu HTTP artifact."""
import argparse,hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'));sys.path.insert(0,str(ROOT/'tests/macro_project08'))
from qualify import original
from read_case import inspect
p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--source',required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=a.artifact.read_bytes();H=lambda b:hashlib.sha256(b).hexdigest();assert H(raw)==a.sha256
with zipfile.ZipFile(io.BytesIO(raw))as z:members={n:z.read(n)for n in z.namelist()if not n.endswith('/')}
def check(hashes):
 names=list(hashes);batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(a.source+':'+n for n in names)+'\n').encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});cursor=0
 for name in names:
  end=batch.index(b'\n',cursor);head=batch[cursor:end].decode().split();assert len(head)==3 and head[1]=='blob';size=int(head[2]);body=batch[end+1:end+1+size];cursor=end+2+size;assert H(body)==hashes[name],name
 assert cursor==len(batch)
 return dict(actual_source=a.source,source_files_verified=len(names),all_original_Git_source_hashes_exact=True)
result=inspect(members.__getitem__,a.output.parent/(a.output.stem+'-read'),'Ubuntu',a.opt,original(),check);assert result['project_producer']==result['default_producer']==a.source;result.update(artifact_sha256=a.sha256,all_original_HTTP_members_read=len(members));a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='states'}))
