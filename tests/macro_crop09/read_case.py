"""Independent original executable/source/native/ledger readback; no execution."""
import hashlib,io,json,math,struct,zipfile,zlib
from pathlib import PurePosixPath
from macro_crop09 import prepare
from macro_inventory_general07 import read_inventory
H=lambda b:hashlib.sha256(b).hexdigest()
basename=lambda n:PurePosixPath(n.replace('\\','/')).name

def physical_words(a,b,old,new):
 assert len(a)==len(b) and all(zlib.crc32(x[:-4])==struct.unpack('<I',x[-4:])[0]for x in(a,b))
 q=struct.unpack('<'+str((len(a)-4)//8)+'q',a[:-4]);r=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);n=q[13];start=26+2*n;nd=q[start+2];surface=start+7+nd+5*nd*n+n;certificate=surface+18;identities=(3,certificate+1)
 if q[surface+2]==2:assert q[surface+4]==r[surface+4]==1;identities+=(surface+5,)
 else:assert q[surface+4]==r[surface+4]==0 and q[surface+5]==r[surface+5]==0
 assert all(q[i]==old and r[i]==new for i in identities)
 assert all(x==y for i,(x,y)in enumerate(zip(q,r))if i not in identities)
 return dict(words=len(q),declared_identity_words=list(identities),all_other_native_words_exact=True)

def inspect(read,out,host,opt,source_check):
 out.mkdir(parents=True,exist_ok=False);record=lambda n:json.loads(read(n));q=record('crop-evidence/RESULT.json');meta=record('crop-build/bundle/APPLICATION.json');b=meta['build']
 assert q['complete']and q['optimization']==opt and b['build_complete']and b['optimization']==opt
 expected=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']+(['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']if opt=='O0'else[])
 assert [f for f in b['flags']if not f.startswith(('-I','-J'))]==expected
 hashes=dict(meta['host'])
 for row in b['compile']:
  hashes[row['source']]=row['source_sha256'];c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if PurePosixPath(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
 assert b['link']['returncode']==0 and not b['link']['censored']and b['link']['seconds']<=b['link']['limit_seconds']==20
 assert H(read('crop-build/bundle/native-build/'+basename(b['executable'])))==b['executable_sha256']
 source=out/'source';source.mkdir()
 for name,digest in meta['sources'].items():
  rel=PurePosixPath(name);assert not rel.is_absolute()and '..'not in rel.parts;body=read('crop-build/bundle/source/'+name);assert H(body)==digest;p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 data=prepare(source/'project.json');assert data['material']==meta['material']and meta['interval_ends_day']==[.001,.002]and meta['native_limit_seconds']==20
 assert set(data['packets'])==set(meta['packets'])
 for name,body in data['packets'].items():assert read('crop-build/bundle/'+name)==body and H(body)==meta['packets'][name]
 binding=H(json.dumps({k:meta[k]for k in('material','sources','packets','host')}|{'executable':b['executable_sha256']},sort_keys=True).encode());assert binding==meta['binding']
 native={n:read('crop-evidence/'+n)for n in ('hot/native.bin-initial.bin','hot/native.bin-first.bin','hot/native.bin','cold/native.bin-initial.bin','cold/native.bin')};states={n:read_inventory(body,data['typed'])for n,body in native.items()}
 assert native['cold/native.bin-initial.bin']==native['hot/native.bin-first.bin']and native['cold/native.bin']==native['hot/native.bin']
 assert read('crop-evidence/hot/accepted-history.json')==read('crop-evidence/cold/accepted-history.json')
 history=record('crop-evidence/hot/accepted-history.json');assert history['binding']==binding and history['native_sha256']==H(native['hot/native.bin'])and len(history['rows'])==2
 hot_states=[states['hot/native.bin-initial.bin'],states['hot/native.bin-first.bin'],states['hot/native.bin']];assert[s['clock']for s in hot_states]==[0,.001,.002]and[s['revision']for s in hot_states]==[0,1,2]
 assert all(s['native_version']==4 and s['native_geometry_certified']for s in hot_states)
 routes=[];root_total=0.0;component_max=0.0
 for mode in ('hot','cold'):
  run=record('crop-evidence/'+mode+'/RESULT.json');c=run['route'];assert run['complete']and run['status']=='SOURCE_WINDOW_COMPLETED'and c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds']==20
  saved=read('crop-evidence/'+mode+'/stdout');stdout=c['stdout'];expected_saved=stdout.replace('\n','\r\n')if host=='Windows'else stdout;assert saved==expected_saved.encode()
  lines=lambda prefix:[list(map(float,l.split()[1:]))for l in stdout.splitlines()if l.split()and l.split()[0]==prefix]
  roots=lines('CROP09_ROOT');inventories=lines('PUBLIC_INVENTORY');configuration=lines('CROP09_SOURCE');assert len(configuration)==1 and 0<configuration[0][0]<=len(data['typed'].dz_cm) and configuration[0][1]>0 and configuration[0][2]==1
  selected=history['rows']if mode=='hot'else history['rows'][1:];assert len(roots)==len(inventories)==len(selected)
  for i,(row,v,inv)in enumerate(zip(selected,roots,inventories)):
   assert len(v)==len(inv)==6 and all(math.isfinite(x)for x in v+inv)and v[2]>0 and 0<=v[3]<=1e-10 and abs(inv[2]-inv[1]-inv[3]+inv[4])<=1e-9
   assert(row['t0'],row['t1'],row['root_uptake_cm'],row['maximum_component_residual_cm'],row['in_cm'],row['out_cm'])==tuple(v)
   index=i if mode=='hot'else 1;before,after=hot_states[index:index+2];assert row['t0']==before['clock']and row['t1']==after['clock']and row['stocks_start_cm']==before['stocks_cm']and row['stocks_end_cm']==after['stocks_cm']
   assert abs(after['stock_cm']-before['stock_cm']-row['in_cm']+row['out_cm'])<=1e-9
   component_max=max(component_max,v[3])
   if mode=='hot':root_total+=v[2]
  assert run['actual_positive_root_uptake_cm']==sum(x['root_uptake_cm']for x in history['rows'])
  routes.append(dict(mode=mode,seconds=c['seconds'],limit_seconds=20))
 assert abs(hot_states[-1]['stock_cm']-hot_states[0]['stock_cm']-sum(r['in_cm']for r in history['rows'])+sum(r['out_cm']for r in history['rows']))<=1e-9
 with zipfile.ZipFile(io.BytesIO(read('crop-evidence/hot/accepted-first.zip')))as z:
  assert set(z.namelist())=={'native.bin','record.json'}and z.read('native.bin')==native['hot/native.bin-first.bin'];checkpoint=json.loads(z.read('record.json'));assert checkpoint==dict(binding=binding,rows=history['rows'][:1],native_sha256=H(z.read('native.bin')))
 original_id=6906876280054752825;comparisons=[]
 for suffix in ('-initial.bin','-first.bin',''):
  comparisons.append(physical_words(read('crop-evidence/reference.bin'+suffix),read('crop-evidence/hot/native.bin'+suffix),original_id,meta['material']['material_id']))
 labels={'unsupported-crop','unsupported-root','unsupported-water','same-day-source-window','source-regeneration-not-CRC','wrong-binding','wrong-clock','wrong-water','zero-root','wrong-stock'}
 assert {n['label']for n in q['negatives']}==labels and all(n['refused']for n in q['negatives'])
 for label in ('unsupported-crop','unsupported-root','unsupported-water','same-day-source-window'):
  folder=label if label!='same-day-source-window'else'source-window-after-day';base='crop-evidence/'+folder+'/';manifest=record(base+'project.json');target=out/folder;target.mkdir();(target/'project.json').write_bytes(read(base+'project.json'))
  for entry in manifest['inputs'].values():p=target/entry['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(read(base+entry['path']))
  try:prepare(target/'project.json')
  except ValueError:pass
  else:raise AssertionError('Malformed source accepted '+label)
 forged=read('crop-evidence/CRC-correct-forged-controls.bin');assert zlib.crc32(forged[:-4])==struct.unpack('<I',forged[-4:])[0]and forged!=data['packets']['controls09.bin']
 for label in ('wrong-binding','wrong-clock','wrong-water','zero-root','wrong-stock'):
  with zipfile.ZipFile(io.BytesIO(read('crop-evidence/'+label+'.zip')))as z:
   payload=z.read('native.bin');r=json.loads(z.read('record.json'));assert payload==native['hot/native.bin-first.bin'];row=r['rows'][0]
   if label=='wrong-binding':assert r['binding']!=binding
   elif label=='wrong-clock':assert row['t1']!=.001
   elif label=='wrong-water':assert abs(sum(row['stocks_end_cm'])-sum(row['stocks_start_cm'])-row['in_cm']+row['out_cm'])>1e-9
   elif label=='zero-root':assert row['root_uptake_cm']==0
   else:assert row['stocks_end_cm']!=hot_states[1]['stocks_cm']
 return dict(host=host,optimization=opt,producer=q['original_execution_source'],source_proof=source_check(hashes),actual_root_uptake_cm=root_total,maximum_component_residual_cm=component_max,own_native_and_cumulative_history_exact=True,original_constructor_physical_native_comparisons=comparisons,ten_original_refusals_reread=True,routes=routes,native_sha256=H(native['hot/native.bin']),final_stocks_cm=hot_states[-1]['stocks_cm'],material_sha256=H(data['packets']['material.bin']),complete=True,native_calls=0,compiler_calls=0)
