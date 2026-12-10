"""Independent read-only qualification of original retained production receipts."""
import hashlib,importlib.util,json,math,struct,sys,zipfile,io
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_crop09 import prepare,HOST
from macro_inventory_general07 import read_inventory
H=lambda b:hashlib.sha256(b).hexdigest()
KINDS=('positive','zero-demand','full-drought')
BUDGET=('root_potential_cm','root_drought_reduction_cm','root_oxygen_reduction_cm')
spec=importlib.util.spec_from_file_location('literal_crop_native_comparator',ROOT/'tests/macro_crop09/read_case.py');comparator=importlib.util.module_from_spec(spec);spec.loader.exec_module(comparator)

def inspect(read,opt,scratch,check_sources):
 result=json.loads(read('evidence/RESULT.json'));assert result['complete']and result['optimization']==opt
 assert [c['kind']for c in result['contexts']]==list(KINDS)
 contexts=[];routes=[]
 for c in result['contexts']:
  kind=c['kind'];prefix='evidence/'+kind+'/';bp='build/'+kind+'/';meta=json.loads(read(bp+'APPLICATION.json'))
  folder=scratch/kind
  for name in meta['sources']:
   body=read(bp+'source/'+name);assert H(body)==meta['sources'][name];p=folder/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
  data=prepare(folder/'project.json');assert data['material']==meta['material']
  for n,b in data['packets'].items():assert read(bp+n)==b and H(b)==meta['packets'][n]
  assert set(meta['host'])==set(HOST);check_sources(meta['host'])
  build=meta['build'];assert build['build_complete']and build['optimization']==opt
  expected=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']+(['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']if opt=='O0'else[])
  assert [f for f in build['flags']if not f.startswith(('-I','-J'))]==expected
  assert build['link']['returncode']==0 and not build['link']['censored']and build['link']['seconds']<=build['link']['limit_seconds']==20
  check_sources({r['source']:r['source_sha256']for r in build['compile']})
  for row in build['compile']:
   command=row['command'];assert command['returncode']==0 and not command['censored']and command['seconds']<=command['limit_seconds']
   assert command['limit_seconds']==(60 if Path(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
  assert H(read(bp+'native-build/'+PurePosixPath(build['executable'].replace('\\','/')).name))==build['executable_sha256']
  hot=read(prefix+'hot/native.bin');cold=read(prefix+'cold/native.bin');assert hot==cold and H(hot)==c['native_sha256']
  history=json.loads(read(prefix+'hot/accepted-history.json'));assert read(prefix+'hot/accepted-history.json')==read(prefix+'cold/accepted-history.json')
  assert history['schema']=='macro-v5-crop-history/2'and history['binding']==meta['binding']and history['native_sha256']==H(hot)
  initial=read_inventory(read(prefix+'hot/native.bin-initial.bin'),data['typed']);first=read_inventory(read(prefix+'hot/native.bin-first.bin'),data['typed']);final=read_inventory(hot,data['typed'])
  assert [s['clock']for s in(initial,first,final)]==[0,.001,.002]
  rows=history['rows'];assert rows==c['rows']and len(rows)==2
  for row,a,b in zip(rows,(initial,first),(first,final)):
   assert row['t0']==a['clock']and row['t1']==b['clock']and row['stocks_start_cm']==a['stocks_cm']and row['stocks_end_cm']==b['stocks_cm']
   actual,potential,drought,oxygen=[row[k]for k in('root_uptake_cm',*BUDGET)]
   assert all(math.isfinite(x)and x>=0 for x in(actual,potential,drought,oxygen))and abs(potential-actual-drought-oxygen)<=1e-12
   assert 0<=row['maximum_component_residual_cm']<=1e-10
   assert abs(b['stock_cm']-a['stock_cm']-row['in_cm']+row['out_cm'])<=1e-9
   assert oxygen==0
   if kind=='positive':assert actual>0 and actual==potential and drought==0
   elif kind=='zero-demand':assert actual==potential==drought==0
   else:assert actual==0 and potential==drought and potential>0
  with zipfile.ZipFile(io.BytesIO(read(prefix+'hot/accepted-first.zip')))as z:
   record=json.loads(z.read('record.json'));assert z.read('native.bin')==read(prefix+'hot/native.bin-first.bin')and record['rows']==rows[:1]and record['schema']==history['schema']and record['binding']==history['binding']
  assert read(prefix+'cold/imported-native.bin')==read(prefix+'cold/native.bin-initial.bin')==read(prefix+'hot/native.bin-first.bin')
  for label in ('hot','cold'):
   r=json.loads(read(prefix+label+'/RESULT.json'));route=r['route'];assert r['complete']and r['status']=='SOURCE_WINDOW_COMPLETED'
   assert route['returncode']==0 and not route['censored']and route['limit_seconds']==20 and route['seconds']<=20
   parsed=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='CROP10_ROOT_BUDGET']
   relevant=rows if label=='hot'else rows[1:];assert parsed==[[r[k]for k in('t0','t1',*BUDGET,'root_uptake_cm')]for r in relevant]
   if kind=='full-drought':assert max(float(l.split()[-1])for l in route['stdout'].splitlines()if 'CROP10_ROOT_HEAD_MAX'in l)<-40
   routes.append(dict(kind=kind,mode=label,seconds=route['seconds'],limit_seconds=20))
  reference=json.loads(read(prefix+'REFERENCE.json'));assert reference['returncode']==0 and not reference['censored']and reference['seconds']<=20 and reference['limit_seconds']==20
  original_id=struct.unpack_from('<q',read(prefix+'source/reference/native-input/material.bin'),32)[0]
  for suffix in ('-initial.bin','-first.bin',''):
   comparator.physical_words(read(prefix+'reference.bin'+suffix),read(prefix+'hot/native.bin'+suffix),original_id,meta['material']['material_id'])
  routes.append(dict(kind=kind,mode='reference',seconds=reference['seconds'],limit_seconds=20))
  assert len(c['negatives'])==9 and all(n['refused']for n in c['negatives'])
  for n in c['negatives']:
   if n['label']=='changed-source-packet':continue
   with zipfile.ZipFile(io.BytesIO(read(prefix+n['label']+'.zip')))as z:assert z.read('native.bin')==read(prefix+'hot/native.bin-first.bin')and json.loads(z.read('record.json'))!=record
  contexts.append(dict(kind=kind,native_sha256=H(hot),actual_uptake_cm=sum(r['root_uptake_cm']for r in rows),accounted_potential_cm=sum(r['root_potential_cm']for r in rows),drought_reduction_cm=sum(r['root_drought_reduction_cm']for r in rows),maximum_component_residual_cm=max(r['maximum_component_residual_cm']for r in rows),own_cold_exact=True,refusals=9))
 assert contexts[0]['native_sha256']=='6bc84079704b2ae1990bdbef31d3a71c998886463767265e479b30e98b4945ab'
 return dict(producer=result['source_commit'],optimization=opt,contexts=contexts,routes=routes,native_calls=0,compiler_calls=0,complete=True)
