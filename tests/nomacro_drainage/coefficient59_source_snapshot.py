"""Capture exact indexed source blobs from materialized bytes without lazy fetch."""
from pathlib import Path
import hashlib,json,os,stat,subprocess,zipfile
SCOPES=('app','src','tools','tests','.github/workflows/nomacro-external-coefficient59.yml')
H=lambda b:hashlib.sha256(b).hexdigest()

def capture(repository,expected_head,output,manifest,scopes=None):
 repository=Path(repository);output=Path(output);manifest=Path(manifest)
 env=dict(os.environ,GIT_NO_LAZY_FETCH='1')
 git=lambda *v:subprocess.check_output(['git',*v],cwd=repository,env=env,timeout=30)
 assert git('rev-parse','HEAD').decode().strip()==expected_head
 selected=SCOPES if scopes is None else tuple(scopes)
 assert selected and all(value in (*SCOPES,'.github/workflows/nomacro-nearest-coefficient57.yml','.github/workflows/nomacro-nearest57-diagnostic.yml','.github/workflows/nomacro-nearest57-recovery.yml') for value in selected)
 entries=git('ls-files','--stage','-z','--',*selected).split(b'\0');records={}
 assert not output.exists() and not manifest.exists()
 blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for entry in entries:
   if not entry:continue
   header,name=entry.split(b'\t',1);mode,oid,stage=header.decode().split();name=name.decode('utf8')
   assert stage=='0' and mode in ('100644','100755','120000') and name not in records
   path=repository/name
   raw=os.readlink(path).encode() if mode=='120000' else path.read_bytes()
   # Recover a possible checkout EOL transform only when the exact original
   # Git blob ID proves the recovered bytes. Never accept approximate source.
   candidates={raw,raw.replace(b'\r\n',b'\n'),raw.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')}
   matches=[b for b in candidates if blob(b)==oid];assert len(matches)==1,('Materialized source not exact to index',name)
   original=matches[0];info=zipfile.ZipInfo(name);info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED
   info.external_attr=((stat.S_IFLNK|0o777) if mode=='120000' else (stat.S_IFREG|(0o755 if mode=='100755' else 0o644)))<<16
   z.writestr(info,original)
   records[name]=dict(mode=mode,indexed_git_blob=oid,bytes=len(original),sha256=H(original),actual_working_bytes_sha256=H(raw),working_EOL_conversion_recovered=(original!=raw))
 assert records and git('rev-parse','HEAD').decode().strip()==expected_head
 with zipfile.ZipFile(output) as z:
  assert z.testzip() is None
  for name,item in records.items():assert H(z.read(name))==item['sha256']
 result=dict(status='EXACT_INDEXED_SOURCE_BLOBS_CAPTURED_FROM_MATERIALIZED_WORKING_BYTES_WITHOUT_LAZY_FETCH',actual_source=expected_head,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),archive=output.name,bytes=output.stat().st_size,sha256=H(output.read_bytes()),files=records,network_or_git_archive_executions=0,compiler_executions=0,model_executions=0)
 manifest.write_text(json.dumps(result,indent=2)+'\n');return result
