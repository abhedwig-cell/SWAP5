"""Preserve actual source and raw roles once, without model execution."""
import argparse,hashlib,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git_bodies(ref,names):
 names=list(names);raw=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(ref+':'+n for n in names)+'\n').encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});at=0;result={}
 for name in names:
  end=raw.index(b'\n',at);header=raw[at:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);result[name]=raw[end+1:end+1+size];at=end+size+2
 assert at==len(raw);return result
def preserve(work,output):
 files=[];sources=[];bodies={}
 def add(rows,name,body):
  h=H(body);rows.append(dict(path=name,sha256=h,bytes=len(body),member='bodies/'+h));bodies[h]=body
 evidence=work/'macro-zero10-evidence'
 for p in sorted(evidence.rglob('*')):
  if p.is_file():add(files,'evidence/'+p.relative_to(evidence).as_posix(),p.read_bytes())
 for opt in ('O0','O2'):
  build=work/('macro-zero10-'+opt)
  for p in sorted(build.rglob('*')):
   if p.is_file()and p.suffix not in('.o','.mod'):add(files,'builds/'+opt+'/'+p.relative_to(build).as_posix(),p.read_bytes())
  for kind in ('positive','zero-demand','full-drought'):
   meta=json.loads((build/kind/'APPLICATION.json').read_text());rows={**meta['host'],**{r['source']:r['source_sha256']for r in meta['build']['compile']}}
   for name,h in rows.items():
    body=(ROOT/name).read_bytes();assert H(body)==h,(name,'Changed actual production source');add(sources,name,body)
 # Actions ZIPs retain original HTTP bytes. Retain actual Git compiler sources as well.
 for p in evidence.glob('ubuntu-current-*/*.zip'):
  with zipfile.ZipFile(p)as z:
   for name in z.namelist():
    if name.endswith('/APPLICATION.json')and name.startswith('zero-build/'):
     meta=json.loads(z.read(name));ref=meta['source_head'];hashes={**meta['host'],**{r['source']:r['source_sha256']for r in meta['build']['compile']}}
     actual=git_bodies(ref,hashes)
     for path,h in hashes.items():
      body=actual[path];assert H(body)==h,(ref,path);add(sources,path,body)
 m=dict(schema='macro-zero10-raw/1',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),scope='Three fixed first-window contracts only; manufactured zero cases, no field/seasonal qualification',files=files,source_bytes=sources,excluded_reproducible_intermediates=['*.o','*.mod'],physics_changes=False,budget_changes=False)
 with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  z.writestr('manifest.json',json.dumps(m,indent=2))
  for h,body in sorted(bodies.items()):z.writestr('bodies/'+h,body)
 with zipfile.ZipFile(output)as z:
  for row in files+sources:assert H(z.read(row['member']))==row['sha256']and len(z.read(row['member']))==row['bytes']
 return dict(path=str(output),sha256=H(output.read_bytes()),bytes=output.stat().st_size,raw_roles=len(files),source_roles=len(sources),unique_bodies=len(bodies),all_bytes_readback=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(preserve(a.work,a.output)))
