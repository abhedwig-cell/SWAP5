"""Preserve actual source/raw bytes once; inherited archives remain referenced."""
import argparse,hashlib,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args,body=None):return subprocess.check_output(['git',*args],input=body,cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
def preserve(work,output):
 files=[];sources=[];bodies={};seen=set();e=work/'macro-table12-evidence'
 def add(rows,name,b,**extra):
  h=H(b);rows.append(dict(path=name,sha256=h,bytes=len(b),member='bodies/'+h,**extra));bodies[h]=b
 def source(n,h,ref):
  if(n,h)in seen:return
  p=ROOT/n;b=p.read_bytes()if p.exists()else b'';recipe='actual working source image'
  if H(b)!=h:
   b=git('cat-file','blob',ref+':'+n);recipe='exact producer Git blob'
   if H(b)!=h:b=b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n');recipe='exact producer Git blob with declared Windows CRLF image'
  assert H(b)==h,(n,h,ref);seen.add((n,h));add(sources,n,b,source_ref=ref,recipe=recipe)
 for p in sorted(e.rglob('*')):
  if p.is_file():add(files,'evidence/'+p.relative_to(e).as_posix(),p.read_bytes())
 for opt in('O0','O2'):
  root=work/('macro-table12-'+opt)
  for p in sorted(root.rglob('*')):
   if p.is_file()and p.suffix not in('.o','.mod'):add(files,'builds/'+opt+'/'+p.relative_to(root).as_posix(),p.read_bytes())
  for p in root.rglob('BUILD.json'):
   meta=json.loads(p.read_text())
   for row in meta['compile']:source(row['source'],row['source_sha256'],meta['source_head'])
 receipt=json.loads((e/'CI_RECEIPT.json').read_text())
 for opt in('O0','O2'):
  with zipfile.ZipFile(e/('ubuntu-'+opt)/'artifact.zip')as z:
   for n in z.namelist():
    if n.endswith('/BUILD.json'):
     meta=json.loads(z.read(n))
     for row in meta['compile']:source(row['source'],row['source_sha256'],meta['source_head'])
 m=dict(schema='macro-table12-raw/1',source_head=git('rev-parse','HEAD').decode().strip(),scientific_source=receipt['run']['head_sha'],scientific_run=receipt['run']['id'],windows_cases={'O0':'local003-O0','O2':'local001-O2'},files=files,source_bytes=sources,excluded_reproducible_intermediates=['*.o','*.mod'],inherited_raw_ref='bf901fc5eda19f0364548f78ca49e7c591915748',scope='One inherited original day62 state, day63 source table crossing and own cold to63.002; no new long prefix or field qualification')
 with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED)as z:
  z.writestr('manifest.json',json.dumps(m,indent=2))
  for h,b in sorted(bodies.items()):z.writestr('bodies/'+h,b)
 with zipfile.ZipFile(output)as z:
  for row in files+sources:assert H(z.read(row['member']))==row['sha256']and len(z.read(row['member']))==row['bytes']
 return dict(sha256=H(output.read_bytes()),bytes=output.stat().st_size,raw_roles=len(files),source_roles=len(sources),unique_bodies=len(bodies),all_actual_bytes_readback=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(preserve(a.work,a.output)))
