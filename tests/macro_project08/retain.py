"""Retain actual original project proof, prior/negative roles and compiler bytes."""
import argparse,hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();work=a.root.resolve();ev=work/'macro-project08-evidence';out=ev/'archive001';out.mkdir();archive=out/'RAW_001.zip'
paths=[(p,'evidence/'+p.relative_to(ev).as_posix())for p in ev.rglob('*')if p.is_file()and out not in p.parents];sources=[]
for opt in('O0','O2'):
 base=work/('macro-project08-'+opt)
 for path in base.rglob('*'):
  if path.is_file()and(path.suffix in('.json','.exe','.rsp','.bin')or'input'in path.relative_to(base).parts or'source'in path.relative_to(base).parts):paths.append((path,'builds/'+opt+'/'+path.relative_to(base).as_posix()))
 for path in base.rglob('BUILD.json'):
  d=json.loads(path.read_text());producer=d.get('source_head')
  if not producer:continue
  for row in d.get('compile',[]):sources.append((producer,row['source'],row['source_sha256'],'Original compiler dependency record '+str(path)))
 for path in base.rglob('APPLICATION.json'):
  d=json.loads(path.read_text());producer=d.get('source_head',d.get('host_source_head'))
  for name,digest in d.get('host_sources',{}).items():sources.append((producer,name,digest,'Original actual host source binding '+str(path)))
queries=list(dict.fromkeys((head,name)for head,name,_,_ in sources));batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(head+':'+name for head,name in queries)+'\n').encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});cursor=0;Git={}
for key in queries:
 end=batch.index(b'\n',cursor);header=batch[cursor:end].decode().split();assert len(header)==3 and header[1]=='blob';size=int(header[2]);Git[key]=batch[end+1:end+1+size];cursor=end+2+size
assert cursor==len(batch)
current={name:(ROOT/name).read_bytes()for _,name in queries};manifest=dict(scope='Actual normalized source-project qualification and exact original compiler/host bytes. Prior native/parser/serialization/setup-CI roles stay at their producers; no field or arbitrary legacy conversion claim.',source_parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),original_general07_data='23f92caa195d2a036d990985b228c20650a84842',CI_source='6a18a372a76116c16d9675372d75d9cc9e15cd20',CI_run=48311028995,files=[],source_bytes=[]);seen={};identities=set()
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 def retain(body):
  digest=H(body);member='bodies/'+digest
  if digest not in seen:z.writestr(member,body);seen[digest]=body
  return digest,member
 for path,label in paths:
  body=path.read_bytes();digest,member=retain(body);manifest['files'].append(dict(path=label,original_physical_path=str(path),sha256=digest,bytes=len(body),member=member,role='Original recorded producer/status/source identity governs; refused and superseded attempts are not promoted to current PASS'))
 for head,name,digest,record in sources:
  key=(head,name,digest)
  if key in identities:continue
  identities.add(key);gitbody=Git[(head,name)]
  if H(current[name])==digest:body=current[name];origin='Actual current byte image still matches original recorded producer hash'
  elif H(gitbody)==digest:body=gitbody;origin='Actual immutable original Git blob exactly matches recorded original input hash'
  else:raise AssertionError(('Exact compiler/host source byte image unavailable',head,name,digest))
  assert body.replace(b'\r\n',b'\n')==gitbody.replace(b'\r\n',b'\n'),('Changed original source content',head,name)
  h,member=retain(body);assert h==digest;manifest['source_bytes'].append(dict(path=name,reported_source_head=head,sha256=digest,bytes=len(body),member=member,Git_body_sha256=H(gitbody),Git_bytes_exact=body==gitbody,only_CRLF_LF_difference=body!=gitbody,origin=origin,record=record,role='Actual dependency bytes; reused compile commands remain original in their build records, not relabelled as fresh compilation'))
 z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_INDEX_FILE':str(work/'macro-project08-analysis/data001.index')}
def git(*args,input=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=input).decode().strip()
ref='refs/heads/codex/data-macro-project08';assert not git('for-each-ref','--format=%(refname)',ref);git('read-tree','HEAD');oid=git('hash-object','-w',str(archive));git('update-index','--add','--cacheinfo','100644',oid,'integration/macro-project08/RAW_001.zip');tree=git('write-tree');commit=git('commit-tree',tree,'-p',manifest['source_parent'],'-p',manifest['original_general07_data'],input=b'Preserve exact original normalized macro project source native HTTP and negative qualification with explicit Windows compiler byte images\n');git('update-ref',ref,commit)
raw=subprocess.check_output(['git','cat-file','blob',commit+':integration/macro-project08/RAW_001.zip'],cwd=ROOT,env=env);assert raw==archive.read_bytes()
with zipfile.ZipFile(io.BytesIO(raw))as z:
 for digest,body in seen.items():assert z.read('bodies/'+digest)==body
d=dict(data_commit=commit,archive='integration/macro-project08/RAW_001.zip',sha256=H(raw),bytes=len(raw),original_roles=len(manifest['files']),source_byte_roles=len(manifest['source_bytes']),unique_bodies=len(seen),every_actual_Git_body_reread=True,CI_source=manifest['CI_source'],CI_run=manifest['CI_run'],field_qualified=False,automatic_legacy_project_converter=False);(out/'GIT_CUSTODY.json').write_text(json.dumps(d,indent=2)+'\n');git('push','--no-thin','origin',ref+':'+ref);print(json.dumps(d))
