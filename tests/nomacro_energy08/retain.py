"""Keep exact original scientific bytes once, including failures and interrupted roles."""
from pathlib import Path
import argparse,hashlib,json,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2];PREFIX='integration/nomacro-energy08';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args,input=None):return subprocess.check_output(['git','-c','gc.auto=0',*args],cwd=ROOT,input=input)
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();w=a.work;actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all')
 local=w/'energy08-qualified-work-v1';e=w/'evidence';archive=e/'ENERGY08_LOCAL_RAW_V1.zip';members={}
 for path in sorted(local.rglob('*')):
  if path.is_file() and not path.name.startswith('download-'):
   assert not path.is_symlink();members[path.relative_to(local).as_posix()]=path.read_bytes()
 # Frozen parents are retained by original Git objects, never copied/relabelled.
 for opt in ['O0','O2']:members['parent-custody/'+opt+'.json']=(w/('science07-local-'+opt+'-v1/RETAINED_MEMBERS.json')).read_bytes()
 manifest=dict(retention_source=actor,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()},roles_preserved=['Original failed inactive-gas negative fixture','Original pre-versioned internal observer and its exact generated source','O0-v3 original complete outcome in PREVIOUS_RESULT; overwritten resume status retains separate role','O2-v3 interrupted after model execution; never PASS','Earlier bridge builds preserve their true source actors','Complete V4 actual O0/O2 application and independent later readers'],frozen_parents='Parent custody refers to exact accepted release06 Git archives/members; science07 data parent retained',signed_download_urls_excluded=True)
 members['MANIFEST.json']=json.dumps(manifest,indent=2).encode()+b'\n'
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,body in members.items():z.writestr(name,body)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  for name,body in members.items():assert z.read(name)==body
 additions={'RAW/'+archive.name:archive.read_bytes(),'INDEPENDENT_HTTP.json':(e/'ENERGY08_INDEPENDENT_HTTP.json').read_bytes()}
 for group in ['initial','final']:
  for path in sorted((e/('energy08-http-'+group)).iterdir()):
   if path.suffix in ['.json','.zip']:additions['RAW/http-'+group+'/'+path.name]=path.read_bytes()
 record=dict(actual_retention_source=actor,previous_science_data='fffd066361d6cd2621e82354d119f16c286803f3',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in additions.items()},original_HTTP_ZIPs_unrecompressed=True,scientific_equivalence_of_extended_physics_to_B1=False,canonical_admitted=False)
 additions['RAW_CUSTODY.json']=json.dumps(record,indent=2).encode()+b'\n'
 def entries(spec):
  try:raw=git('ls-tree','-z',spec)
  except subprocess.CalledProcessError:return {}
  return {name:header for row in raw.split(b'\0') if row for header,name in [row.split(b'\t',1)]}
 def update(tree,changes):
  rows=entries(tree) if tree else {};groups={}
  for path,body in changes.items():
   first,sep,last=path.partition('/')
   if sep:groups.setdefault(first,{})[last]=body
   else:rows[first.encode()]=b'100644 blob '+git('hash-object','-w','--stdin',input=body).strip()
  for first,children in groups.items():
   old=rows.get(first.encode());sub=old.split()[-1].decode() if old else None
   rows[first.encode()]=b'040000 tree '+update(sub,children).encode()
  return git('mktree','-z',input=b''.join(header+b'\t'+name+b'\0' for name,header in sorted(rows.items()))).decode().strip()
 tree=update(git('rev-parse','HEAD^{tree}').decode().strip(),{PREFIX+'/'+n:b for n,b in additions.items()})
 commit=git('commit-tree',tree,'-p',actor,'-p','fffd066361d6cd2621e82354d119f16c286803f3',input=b'Preserve exact energy08 local and original HTTP evidence, failures and true actors\n').decode().strip()
 for name,body in additions.items():assert git('cat-file','blob',commit+':'+PREFIX+'/'+name)==body
 git('update-ref','refs/heads/codex/nomacro-energy08-data01',commit,'0'*40)
 result=dict(data_commit=commit,files=record['files'],all_real_Git_bytes_read_back=True)
 (e/'ENERGY08_GIT_CUSTODY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
if __name__=='__main__':main()
