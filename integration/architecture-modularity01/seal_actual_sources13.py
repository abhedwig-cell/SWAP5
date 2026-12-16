"""Locate actual recorded compiled/host bytes in retained Git source actors."""
import argparse,hashlib,io,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--actor',action='append',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();packages=[];requests={};refs={head,'f14b8818da7dd86a4e4bf4cc286aeac08c52ee27'}
 for root in a.actor:
  for path in sorted(root.rglob('APPLICATION.json')):
   m=json.loads(path.read_text());b=m.get('build',{})
   if not isinstance(b,dict)or not b.get('compile'):continue
   actors=[x for x in(b.get('source_head'),m.get('host_source_head'),m.get('source_head'))if isinstance(x,str)and len(x)==40];refs.update(actors);sources={r['source']:r['source_sha256']for r in b['compile']};sources.update(m.get('host_sources',m.get('host',{})))
   for name,digest in sources.items():requests.setdefault((name,digest),set()).update(actors)
   packages.append(dict(application=str(path),application_sha256=H(path.read_bytes()),compiler_sha256=b['compiler_sha256'],optimization=b['optimization'],actual_build_source=b.get('source_head'),actual_host_source=m.get('host_source_head',m.get('source_head')),executable_sha256=b['executable_sha256'],sources=sources))
 trees={};oids=set()
 for ref in sorted(refs):
  tree={line.split('\t',1)[1]:line.split()[2]for line in subprocess.check_output(['git','ls-tree','-r',ref],cwd=R,text=True).splitlines()};trees[ref]=tree
  oids.update(tree[name]for name,_ in requests if name in tree)
 payload=subprocess.check_output(['git','cat-file','--batch'],cwd=R,input=('\n'.join(sorted(oids))+'\n').encode());stream=io.BytesIO(payload);bodies={}
 while stream.tell()<len(payload):
  oid,kind,size=stream.readline().decode().split();assert kind=='blob';body=stream.read(int(size));assert stream.read(1)==b'\n';assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==oid;bodies[oid]=body
 identity=[]
 for(name,digest),preferred in sorted(requests.items()):
  found=None
  for ref in sorted(preferred)+sorted(refs-preferred):
   oid=trees[ref].get(name)
   if oid is None:continue
   body=bodies[oid]
   for decoded,recipe in((body,'Exact retained Git blob bytes'),(body.replace(b'\n',b'\r\n'),'Git LF -> CRLF, exact actual recorded source SHA256')):
    if H(decoded)==digest:found=dict(path=name,actual_source_sha256=digest,retained_ref=ref,retained_blob=oid,retained_blob_sha256=H(body),actual_source_decoding=recipe);break
   if found:break
  assert found is not None,('Unretained actual source bytes',name,digest)
  identity.append(found)
 a.output.write_text(json.dumps(dict(actual_source_actors=head,packages=packages,actual_source_identities=identity,all_recorded_actual_source_bytes_retained=True,no_regeneration_substitute=True,diagnostic_generated_sources='Exact generated .f90, objects, link response, exe and logs are separately retained inside owned raw actor archives.'),indent=2)+'\n');print('Actual sources retained',len(identity),'across',len(packages),'applications')
if __name__=='__main__':main()
