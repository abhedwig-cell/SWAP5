"""Preserve actual hashed Windows compiler/host inputs, including CRLF byte images."""
import hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];work=Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8');ev=work/'macro-general07-evidence';out=ev/'source-capsule003';out.mkdir();archive=out/'SOURCE_BYTES_003.zip';H=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for path in ev.rglob('RESULT.json'):
 if any(p.startswith('owner-')or p.startswith('archive')for p in path.relative_to(ev).parts):continue
 d=json.loads(path.read_text());producer=d.get('source_commit')
 if not producer:continue
 for r in d.get('objects',[]):
  if r.get('source')and r.get('source_sha256'):rows.append((producer,r['source'],r['source_sha256'],str(path)))
 if d.get('caller_source_sha256'):rows.append((producer,'tests/macro_general07/dimensioned_handoff.f90',d['caller_source_sha256'],str(path)))
for opt,label in [('O0','public001'),('O2','public002')]:
 d=json.loads((work/('macro-general07-'+opt)/label/'APPLICATION.json').read_text())
 for r in d['build']['compile']:rows.append((d['build']['source_head'],r['source'],r['source_sha256'],'Original complete public build source binding'))
 for name,digest in d['host_sources'].items():rows.append((d['host_source_head'],name,digest,'Original public host source binding'))
queries=list(dict.fromkeys((producer,name)for producer,name,_,_ in rows));batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(producer+':'+name for producer,name in queries)+'\n').encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});cursor=0;Git_bodies={}
for key in queries:
 end=batch.index(b'\n',cursor);head=batch[cursor:end].decode().split();assert len(head)==3 and head[1]=='blob';size=int(head[2]);Git_bodies[key]=batch[end+1:end+1+size];cursor=end+2+size
assert cursor==len(batch)
current_bodies={name:(ROOT/name).read_bytes()if(ROOT/name).is_file()else b''for _,name in queries}
manifest=dict(scope='Exact original hashed compiler/host byte inputs. CRLF/LF differences from Git are explicit, not relabelled as byte-identical source.',raw_data='23f92caa195d2a036d990985b228c20650a84842',files=[]);seen={};identities=set()
for producer,name,digest,record in rows:
 key=(producer,name,digest)
 if key in identities:continue
 identities.add(key)
 gitbody=Git_bodies[(producer,name)]
 current=current_bodies[name]
 if H(current)==digest:body=current;origin='Verified current byte image still identical to actual producer hash'
 elif H(gitbody)==digest:body=gitbody;origin='Actual original immutable Git body hash exactly matches producer input'
 else:raise AssertionError(('Exact original source byte image unavailable',producer,name,digest))
 assert body.replace(b'\r\n',b'\n')==gitbody.replace(b'\r\n',b'\n'),('Non-line-ending source difference',producer,name)
 seen[digest]=body
 manifest['files'].append(dict(path=name,producer=producer,sha256=digest,bytes=len(body),member='bodies/'+digest,Git_body_sha256=H(gitbody),Git_bytes_exact=body==gitbody,only_CRLF_LF_difference=body!=gitbody,origin=origin,record=record))
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for digest,body in seen.items():z.writestr('bodies/'+digest,body)
 z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(archive)as z:
 for digest,body in seen.items():assert z.read('bodies/'+digest)==body
env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_INDEX_FILE':str(work/'macro-general07-analysis/source003.index')}
def git(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input).decode().strip()
ref='refs/heads/codex/data-macro-general07';old='23f92caa195d2a036d990985b228c20650a84842';assert git('rev-parse',ref)==old
git('read-tree',old);oid=git('hash-object','-w',str(archive));git('update-index','--add','--cacheinfo','100644',oid,'integration/macro-general07/SOURCE_BYTES_003.zip');tree=git('write-tree');commit=git('commit-tree',tree,'-p',old,'-p',git('rev-parse','HEAD'),input=b'Preserve exact original hashed Windows source byte images and explicit Git line-ending relationship\n');git('update-ref',ref,commit,old)
raw=subprocess.check_output(['git','cat-file','blob',commit+':integration/macro-general07/SOURCE_BYTES_003.zip'],cwd=ROOT,env=env);assert raw==archive.read_bytes()
with zipfile.ZipFile(io.BytesIO(raw))as z:
 for digest,body in seen.items():assert z.read('bodies/'+digest)==body
receipt=dict(data_commit=commit,archive='integration/macro-general07/SOURCE_BYTES_003.zip',sha256=H(raw),bytes=len(raw),original_source_roles=len(manifest['files']),unique_source_bodies=len(seen),roles_with_explicit_CRLF_LF_difference=sum(x['only_CRLF_LF_difference']for x in manifest['files']),every_actual_Git_body_reread=True,no_compiler_or_model_calls=True)
(out/'GIT_CUSTODY.json').write_text(json.dumps(receipt,indent=2)+'\n');git('push','--no-thin','origin',ref+':'+ref);print(json.dumps(receipt))
