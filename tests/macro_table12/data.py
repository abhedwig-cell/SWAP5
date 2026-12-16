"""Read immutable original evidence and actual compiled images, without replay."""
import hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
from read_case import inspect
from fixture import DATA,ARCHIVES,ensure,git
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def verify():
 custody=json.loads((ROOT/'integration/macro-table12/RAW_CUSTODY.json').read_text());ensure(custody['commit'])
 raw=git('cat-file','blob',custody['commit']+':'+custody['path']);assert H(raw)==custody['sha256']
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  m=json.loads(z.read('manifest.json'));bodies={}
  for row in m['files']+m['source_bytes']:
   b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['sha256']]=b
 paths={r['path']:r for r in m['files']};read=lambda n:bodies[paths[n]['sha256']];actual={(r['path'],r['sha256']):bodies[r['sha256']]for r in m['source_bytes']}
 names=sorted({n for n,h in actual});raw_current=git('cat-file','--batch',body=('\n'.join('HEAD:'+n for n in names)+'\n').encode());at=0;current_images={}
 for name in names:
  end=raw_current.index(b'\n',at);header=raw_current[at:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);current_images[name]=raw_current[end+1:end+1+size];at=end+size+2
 assert at==len(raw_current)
 def check_build(b):
  for row in b['compile']:
   image=actual[(row['source'],row['source_sha256'])];current=current_images[row['source']];assert image.replace(b'\r\n',b'\n')==current.replace(b'\r\n',b'\n'),row['source']
 ensure(DATA);selected={}
 for name,digest in ARCHIVES.items():
  b=git('cat-file','blob',DATA+':integration/macro-release06/'+name);assert H(b)==digest
  with zipfile.ZipFile(io.BytesIO(b))as z:
   old=json.loads(z.read('manifest.json'));rows={r['path']:r for r in old['files']}
   wanted=['builds/O2/build006/input/native-input/'+n for n in ('material.bin','crop-1.bin')]if name.startswith('PRE')else['evidence/O0-full006/day-0063/'+n for n in ('native.bin','native.bin-initial.bin')]
   for n in wanted:
    row=rows[n];b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];selected[n.split('/')[-1]]=b
 receipt=json.loads(read('evidence/CI_RECEIPT.json'));assert receipt['run']['id']==m['scientific_run'] and receipt['run']['head_sha']==m['scientific_source'] and receipt['run']['conclusion']=='success'
 assert len(receipt['jobs']['jobs'])==2 and all(j['conclusion']=='success'for j in receipt['jobs']['jobs'])
 contexts=[]
 def case(readcase,host,opt,readexe):
  r=json.loads(readcase('RESULT.json'));check_build(r['build']);check_build(r['reference_build'])
  for build in (r['build'],r['reference_build']):assert H(readexe(build))==build['executable_sha256']
  assert readcase('native.bin-initial.bin')==selected['native.bin-initial.bin']
  if host=='Windows':assert readcase('native.bin-boundary.bin')==selected['native.bin']
  return dict(host=host,**inspect(readcase,selected['material.bin'],selected['crop-1.bin']))
 for opt in ('O0','O2'):
  prefix='evidence/'+m['windows_cases'][opt]+'/'
  def winexe(b):
   n=b['executable'].replace('\\','/').split('/macro-table12-'+opt+'/')[1];return read('builds/'+opt+'/'+n)
  contexts.append(case(lambda n:read(prefix+n),'Windows',opt,winexe))
  raw=read('evidence/ubuntu-'+opt+'/artifact.zip');a=next(a for a in receipt['artifacts']['artifacts']if a['name']=='macro-table12-'+opt);assert H(raw)==a['digest'].split(':')[1]
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   def linuxexe(b):return z.read('table-build/'+b['executable'].split('/table-build/')[1])
   c=case(lambda n:z.read('table-evidence/'+n),'Ubuntu',opt,linuxexe);assert c['producer']==m['scientific_source'];contexts.append(c)
 for host in ('Windows','Ubuntu'):
  assert len({c['native_sha256']for c in contexts if c['host']==host})==len({c['boundary_sha256']for c in contexts if c['host']==host})==1
 cross_host_exact=len({c['native_sha256']for c in contexts})==1
 return dict(data_commit=custody['commit'],archive_sha256=custody['sha256'],scientific_source=m['scientific_source'],scientific_run=m['scientific_run'],raw_roles=len(m['files']),actual_source_roles=len(m['source_bytes']),contexts=contexts,same_host_O0_O2_native_images_exact=True,cross_host_native_images_exact=cross_host_exact,all_own_restarts_exact=True,maximum_native_seconds=max(c['maximum_native_seconds']for c in contexts),maximum_component_residual_cm=max(c['maximum_component_residual_cm']for c in contexts),maximum_cumulative_residual_cm=max(c['maximum_cumulative_residual_cm']for c in contexts),native_calls=0,compiler_calls=0,full_seasonal_qualified=False,second_field_qualified=False,complete=True)
