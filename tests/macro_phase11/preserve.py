"""Central byte custody for the original first phase, not a regeneration claim."""
import argparse,hashlib,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git_bodies(ref,names):
 names=list(names);raw=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(ref+':'+n for n in names)+'\n').encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});at=0;result={}
 for name in names:
  end=raw.index(b'\n',at);header=raw[at:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);result[name]=raw[end+1:end+1+size];at=end+size+2
 assert at==len(raw);return result
def preserve(work,output):
 files=[];sources=[];bodies={};e=work/'macro-phase11-evidence'
 def add(rows,name,b):
  h=H(b);rows.append(dict(path=name,sha256=h,bytes=len(b),member='bodies/'+h));bodies[h]=b
 for p in sorted(e.rglob('*')):
  if p.is_file():add(files,'evidence/'+p.relative_to(e).as_posix(),p.read_bytes())
 for opt,bundle in [('O0','bundle002'),('O2','bundle')]:
  root=work/('macro-phase11-'+opt)
  for p in sorted(root.rglob('*')):
   if p.is_file()and p.suffix not in('.o','.mod'):add(files,'builds/'+opt+'/'+p.relative_to(root).as_posix(),p.read_bytes())
  meta=json.loads((root/bundle/'APPLICATION.json').read_text());hashes={**meta['host'],**{v['source']:v['source_sha256']for v in meta['build']['compile']}}
  for n,h in hashes.items():
   b=(ROOT/n).read_bytes();assert H(b)==h,n;add(sources,n,b)
 for p in e.glob('ubuntu-*/*.zip'):
  with zipfile.ZipFile(p)as z:
   meta=json.loads(z.read('phase-build/bundle/APPLICATION.json'));hashes={**meta['host'],**{v['source']:v['source_sha256']for v in meta['build']['compile']}};actual=git_bodies(meta['source_head'],hashes)
   for n,h in hashes.items():assert H(actual[n])==h,n;add(sources,n,actual[n])
 m=dict(schema='macro-phase11-raw/1',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),scientific_source='40bba7010ca7f539feb88a8764d1e4546cb335f4',scientific_run=48536699739,windows_cases={'O0':'local002-O0','O2':'local001-O2'},windows_bundles={'O0':'bundle002','O2':'bundle'},files=files,source_bytes=sources,excluded_reproducible_intermediates=['*.o','*.mod'],scope='One original first daily fixed crop source transition, no full-season/field extension')
 with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED)as z:
  z.writestr('manifest.json',json.dumps(m,indent=2))
  for h,b in sorted(bodies.items()):z.writestr('bodies/'+h,b)
 with zipfile.ZipFile(output)as z:
  for r in files+sources:assert H(z.read(r['member']))==r['sha256']and len(z.read(r['member']))==r['bytes']
 return dict(sha256=H(output.read_bytes()),bytes=output.stat().st_size,raw_roles=len(files),source_roles=len(sources),unique_bodies=len(bodies),all_actual_bytes_readback=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(preserve(a.work,a.output)))
