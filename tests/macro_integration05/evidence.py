"""Independent read of actual compiled/native bytes; no model replay or promotion."""
import hashlib,io,json,math,re,struct,subprocess,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)

def images(path):
 b=git('show','HEAD:'+path);return {H(b),H(b.replace(b'\r\n',b'\n')),H(b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}

def batch_images(paths,ref='HEAD'):
 paths=sorted(paths);data=subprocess.run(['git','cat-file','--batch'],input=b''.join((ref+':'+p+'\n').encode()for p in paths),cwd=ROOT,capture_output=True,check=True).stdout
 result={};at=0
 for path in paths:
  end=data.index(b'\n',at);header=data[at:end].split();assert len(header)==3 and header[1]==b'blob'
  size=int(header[2]);body=data[end+1:end+1+size];assert data[end+1+size:end+2+size]==b'\n';at=end+2+size
  result[path]={H(body),H(body.replace(b'\r\n',b'\n')),H(body.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
 assert at==len(data);return result

def call(c,limit=20):
 assert c['returncode']==0 and not c.get('censored',False)
 assert math.isfinite(c['seconds'])and 0<=c['seconds']<=limit

class Capsule:
 def __init__(self,b):
  self.z=zipfile.ZipFile(io.BytesIO(b));assert self.z.testzip()is None
  self.index={};seen=set()
  for row in json.loads(self.z.read('manifest.json'))['files']:
   assert row['path']not in self.index and row['member']=='bodies/'+row['sha256']
   assert not Path(row['path']).is_absolute()and '..'not in Path(row['path']).parts
   if row['member']not in seen:
    value=self.z.read(row['member']);assert len(value)==row['bytes']and H(value)==row['sha256'];seen.add(row['member'])
   self.index[row['path']]=row
 def body(self,name):
  row=self.index[name];b=self.z.read(row['member']);assert len(b)==row['bytes']and H(b)==row['sha256'];return b
 def json(self,name):return json.loads(self.body(name))

def paired(text):
 rows=[]
 for line in text.splitlines():
  if line.strip().startswith('PRIORITY04_PAIRED_WATER '):
   a=list(map(float,line.split()[1:]));assert len(a)==11 and all(math.isfinite(x)for x in a)
   t0,t1,md,wd,e,mt,mb,wt,wo,mr,wr=a;assert t1>t0 and e!=0
   matrix=math.fsum([md,-mt,-mb,-e]);macro=math.fsum([wd,-wt,wo,e])
   assert max(abs(matrix),abs(macro),abs(mr),abs(wr))<=1e-12
   assert abs(matrix-mr)<=1e-16 and abs(macro-wr)<=1e-16
   rows.append(dict(t0=t0,t1=t1,matrix_inventory_residual_cm=matrix,macro_inventory_residual_cm=macro,exchange_cm=e))
 assert rows;return rows

def budget(q,tolerance):
 flow=q['external_flux_cm'];start=q['stock_start_cm'];end=q['stock_end_cm']
 assert len(flow)==16 and len(start)==len(end)==6
 assert all(math.isfinite(x)for x in [*flow,*start,*end])
 r=math.fsum([*flow[:7],*(-x for x in flow[7:]),*start,*(-x for x in end)])
 assert abs(r)<=tolerance and abs(r-q['independent_residual_cm'])<=1e-14
 assert abs(q['kernel_residual_cm'])<=tolerance
 return r

def native(b):
 assert len(b)>100 and zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 return b

def read(b,controls=False):
 a=Capsule(b);sources={};summaries={};paired_rows=[]
 paths=set(a.json('default-O0-001/result.json')['sources'])|set(a.json('default-O2-003/result.json')['sources'])
 paths|={'app/hybrid_water/'+p for p in ('daily_host.py','main.f90','donor_adapter.f90')}
 for name in ('grass','hupsel','saltfarm'):paths|={p for p,_ in a.json('source-bindings/'+name+'-BUILD.json')['identity']['kernel_sources']}
 available=batch_images(paths)
 def source(path,digest):
  if path not in sources:sources[path]=available[path]
  assert digest in sources[path],path
 for opt,default,composition,cold in [('O0','default-O0-001','composition-O0-002','current-v5-cold-O0-010'),('O2','default-O2-003','composition-O2-005','current-v5-cold-O2-011')]:
  p=a.json(default+'/result.json');q=a.json(composition+'/result.json');r=a.json(cold+'/result.json')
  assert p['complete']and q['complete']and r['complete']
  assert p['compiler_sha256']==q['compiler_sha256']==r['compiler_sha256']
  assert '-'+opt in p['flags']and '-'+opt in q['flags']
  for flag in ('-ffp-contract=off','-march=x86-64','-mtune=generic'):assert flag in p['flags']and flag in q['flags']
  for path,digest in p['sources'].items():source(path,digest)
  assert p['sources']['tests/macro_core/priority04_core_case.f90']==q['fixture_parent_sha256']
  assert len(p['objects'])==len(q['objects'])-1
  assert q['objects'][:-2]==[dict(row,reused_verified=True)for row in p['objects'][:-1]]
  assert r['coherent_build_receipt_sha256']==H(a.body(composition+'/result.json'))
  assert r['executable_sha256']==q['executable_sha256']and r['compiler_calls']==0
  assert q['generated_source_sha256']==H(a.body(composition+'/composition.f90'))
  for label,record in [(default,p),(composition,q),(cold,r)]:
   for c in record['runs'].values():call(c)
   for name,row in record['files'].items():
    value=a.body(label+'/'+name);assert len(value)==row['bytes']and H(value)==row['sha256']
   for row in record.get('objects',[]):
    if 'compile'in row:call(row['compile'],60 if 'serialized_reference_backend'in row['source']else 20)
   if 'link'in record:call(record['link'])
  assert len(p['runs'])==19
  off=[a.body(composition+'/'+name)for name in ('direct-off.bin','composition-off-before.bin','composition-off-after.bin')];assert off[0]==off[1]==off[2]and len(off[0])==108
  before=native(a.body(composition+'/composition-macro-before.bin'));assert before==native(a.body(composition+'/composition-macro-after.bin'))
  paired_rows+=paired(q['runs']['off-on-off']['stdout'])
  for name in ('exchange','drainage'):assert native(a.body(cold+'/'+name+'-hot.bin'))==native(a.body(cold+'/'+name+'-cold.bin'))
  summaries[opt]=dict(composition_files=q['files'],cold_files=r['files'],default_actual_native_routes=len(p['runs']))
 assert summaries['O0']==summaries['O2']
 named=[]
 for profile,label in [('grass','named-grass-007'),('hupsel','named-hupsel-008'),('saltfarm','named-saltfarm-009')]:
  p=a.json(label+'/result.json');observer=a.json(label+'.observer.json');assert p['complete']and p['actual_input_SWMACRO']==0 and not p['project_declares_macro']
  call(dict(returncode=observer['returncode'],seconds=observer['wall_seconds'],censored=observer['censored']))
  assert observer['stdout_sha256']==H(a.body(label+'.stdout'))and observer['stderr_sha256']==H(a.body(label+'.stderr'))
  meta=a.json('source-bindings/'+profile+'-BUILD.json');assert H(a.body('source-bindings/'+profile+'-BUILD.json'))==p['BUILD_sha256']
  identity=meta['identity'];assert identity['compiler_sha256']==p['compiler_sha256']and meta['executable_sha256']==p['existing_executable_sha256']
  for key,path in [('host','daily_host.py'),('driver','main.f90'),('adapter','donor_adapter.f90')]:source('app/hybrid_water/'+path,identity[key])
  assert identity['kernel_sources']==p['kernel_source_hashes_verified']
  for path,digest in identity['kernel_sources']:source(path,digest)
  for path,digest in meta['inputs'].items():assert H(a.body('source-bindings/'+profile+'-inputs/'+path))==digest
  swp=next(n for n in meta['inputs']if n.endswith('.swp'));body=a.body('source-bindings/'+profile+'-inputs/'+swp)
  assert re.findall(rb'(?mi)^\s*SWMACRO\s*=\s*([+-]?\d+)\b',body)==[b'0']and H(body)==p['input_swp_sha256']
  packages={};receipts={}
  for path,day in [('hot/accepted-column-1-day-1.zip',1),('hot/accepted-column-1-day-2.zip',2),('cold/accepted-column-1-day-2.zip',2),('hot/trial-1/accepted-column-1-day-1.zip',1),('hot/trial-2/accepted-column-1-day-1.zip',1)]:
   raw=a.body(label+'/'+path)
   with zipfile.ZipFile(io.BytesIO(raw))as z:
    assert sorted(z.namelist())==['checkpoint.json','macro.bin','result.end'];cp=json.loads(z.read('checkpoint.json'))
    assert cp['binding']['build']==identity and cp['binding']['inputs']==meta['inputs']
    assert cp['schema']=='swap5-hybrid-water-checkpoint-3';q=cp['receipt']
    # Native private one-day kernel revision starts at one; public coupling
    # revision owns the continued application history. They are distinct.
    assert q['day']==day and q['revision']==1 and q['committed']is True
    if '/trial-'not in path:assert q['coupling']['revision']==day
    else:assert 'coupling'not in q  # private trial checkpoint, never public publication
    budget(q,meta['project']['water_tolerance']);packages[path]={n:z.read(n)for n in ('result.end','macro.bin')};receipts[path]=q
    assert {n:H(v)for n,v in packages[path].items()}==cp['files']
  assert packages['hot/accepted-column-1-day-1.zip']==packages['hot/trial-1/accepted-column-1-day-1.zip']==packages['hot/trial-2/accepted-column-1-day-1.zip']
  assert packages['hot/accepted-column-1-day-2.zip']==packages['cold/accepted-column-1-day-2.zip']
  first=receipts['hot/accepted-column-1-day-1.zip'];second=receipts['hot/accepted-column-1-day-2.zip']
  assert second['stock_start_cm']==first['stock_end_cm']
  assert second['coupling']['origin_sha256']==H(a.body(label+'/hot/accepted-column-1-day-1.zip'))
  named.append(dict(profile=profile,actual_published_native_days=[1,2],cold_complete_native_exact=True,direct_retry_complete_native_exact=True,maximum_daily_inventory_residual_cm=max(abs(budget(x,meta['project']['water_tolerance']))for x in receipts.values()),source_compatibility_fallback_used=False))
 with zipfile.ZipFile(io.BytesIO(a.body('baseline69-original-artifact.zip')))as z:
  predecessor=json.loads(z.read('modular-feedback/mean7-snow-boundary69-admission.json'))
  assert predecessor['current_source']['actual_head']=='5b28544af10acfa9f23a49ccc7fb0140bef78821'
  assert predecessor['status']=='BOUNDED_EXPLICIT_MEAN7_SNOW_BOUNDARY69_CURRENT_SOURCE_FOUR_HOST_EVENT_ROOT_CACHE_NATIVE_COLD_PUBLIC_AND_TRUE68_CANONICAL_PARENT_PASS'
 result=dict(complete=True,scope='Actual candidate byte/source/native reader, original canonical69 owner authority retained; no relabelled predecessor execution.',compiled_source_units_checked=len(sources),O0_O2_complete_images_exact=True,paired_inventory_rows=paired_rows,named= named,macro_extended_ready=False,macro_scientific_equivalence='NOT_QUALIFIED',model_calls=0,compiler_calls=0)
 if controls:
  refusals=[]
  def refuses(label,fn):
   try:fn()
   except(AssertionError,ValueError,KeyError):refusals.append(label)
   else:raise AssertionError('Accepted '+label)
  bad=dict(first,stock_end_cm=[first['stock_end_cm'][0]+1e-4,*first['stock_end_cm'][1:]])
  refuses('unbooked_published_matrix_water',lambda:budget(bad,meta['project']['water_tolerance']))
  refuses('censored_native_success',lambda:call(dict(returncode=0,seconds=.1,censored=True)))
  refuses('native_over_twenty_seconds',lambda:call(dict(returncode=0,seconds=20.0001)))
  refuses('missing_native_duration',lambda:call(dict(returncode=0)))
  bad=bytearray(before);bad[30]^=1;refuses('corrupted_complete_macro_native',lambda:native(bytes(bad)))
  refuses('unopposed_exchange',lambda:paired('PRIORITY04_PAIRED_WATER 0 .001 .01 -.01 .001 0 0 0 0 0 0'))
  result['data_refusals']=refusals;result['negative_role']='Independent reader controls; actual model rollback remains original native test, not these mutations.'
 return result
