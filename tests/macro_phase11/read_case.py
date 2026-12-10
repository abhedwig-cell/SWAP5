"""Independent original source/native/clock/phase/inventory readback; no execution."""
import hashlib,importlib.util,io,json,math,struct,sys,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_phase11 import prepare,HOST
from macro_inventory_general07 import read_inventory
from macro_v5_mapping import scalar,crop_table
H=lambda b:hashlib.sha256(b).hexdigest();BUDGET=('root_potential_cm','root_drought_reduction_cm','root_oxygen_reduction_cm')
spec=importlib.util.spec_from_file_location('phase_physical_comparator',ROOT/'tests/macro_phase11/qualify.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
def inspect(read,opt,scratch,check_sources):
 r=json.loads(read('evidence/RESULT.json'));assert r['complete']and r['optimization']==opt
 meta=json.loads(read('build/APPLICATION.json'));assert meta['schema']=='macro-v5-crop-phase/1'and meta['native_limit_seconds']==20
 for n,h in meta['sources'].items():
  b=read('build/source/'+n);assert H(b)==h;p=scratch/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 data=prepare(scratch/'project.json');assert data['material']==meta['material']and data['calendar_bounds']==meta['calendar_bounds']
 for n,b in data['packets'].items():assert read('build/'+n)==b and H(b)==meta['packets'][n]
 assert set(meta['host'])==set(HOST);check_sources(meta['host']);build=meta['build'];assert build['build_complete']and build['optimization']==opt
 plain=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']+(['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']if opt=='O0'else[]);assert [f for f in build['flags']if not f.startswith(('-I','-J'))]==plain
 check_sources({t['source']:t['source_sha256']for t in build['compile']})
 for t in build['compile']:
  c=t['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if Path(t['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
 assert build['link']['returncode']==0 and not build['link']['censored']and build['link']['seconds']<=build['link']['limit_seconds']==20
 assert H(read('build/native-build/'+PurePosixPath(build['executable'].replace('\\','/')).name))==build['executable_sha256']
 hot=read('evidence/hot/native.bin');assert hot==read('evidence/cold/native.bin')and H(hot)==r['native_sha256']
 initial=read_inventory(read('evidence/hot/native.bin-initial.bin'),data['typed']);boundary_bytes=read('evidence/hot/native.bin-boundary.bin');boundary=read_inventory(boundary_bytes,data['typed']);final=read_inventory(hot,data['typed']);assert [x['clock']for x in(initial,boundary,final)]==[0,1,1.002]
 assert H(read('evidence/hot/native.bin-initial-window.bin'))=='6bc84079704b2ae1990bdbef31d3a71c998886463767265e479b30e98b4945ab'
 assert read('evidence/hot/accepted-history.json')==read('evidence/cold/accepted-history.json');history=json.loads(read('evidence/hot/accepted-history.json'));rows=history['rows'];assert history['binding']==meta['binding']and history['native_sha256']==H(hot)and history['schema']=='macro-v5-crop-phase-history/1'
 text=data['sources'][data['document']['inputs']['crop']['path']].decode('cp1252');stage=2/scalar(text,'LCC');table=crop_table(text,'LAITB');lai=table[1]+(stage-table[0])/(table[2]-table[0])*(table[3]-table[1]);assert history['next_phase']==dict(completed_days=1,development_stage=stage)
 assert history['stocks_start_cm']==initial['stocks_cm']and history['stocks_end_cm']==final['stocks_cm']
 assert abs(final['stock_cm']-initial['stock_cm']-sum(t['in_cm']-t['out_cm']for t in rows))<=1e-9
 with zipfile.ZipFile(io.BytesIO(read('evidence/hot/accepted-boundary.zip')))as z:
  record=json.loads(z.read('record.json'));assert z.read('native.bin')==boundary_bytes and record['next_phase']==history['next_phase']and record['rows']==[t for t in rows if t['t1']<=1]and record['stocks_end_cm']==boundary['stocks_cm']
 assert abs(boundary['stock_cm']-initial['stock_cm']-sum(t['in_cm']-t['out_cm']for t in record['rows']))<=1e-9
 assert read('evidence/cold/native.bin-initial.bin')==read('evidence/cold/imported-native.bin')==boundary_bytes
 routes=[];views=None;windows=None
 for label in ('hot','cold'):
  receipt=json.loads(read('evidence/'+label+'/RESULT.json'));route=receipt['route'];assert receipt['complete']and route['returncode']==0 and not route['censored']and route['limit_seconds']==20 and route['seconds']<=20
  relevant=rows if label=='hot'else[t for t in rows if t['t0']>=1];clock=0 if label=='hot'else 1
  parsed=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='CROP10_ROOT_BUDGET'];inventories=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='PUBLIC_INVENTORY'];assert len(parsed)==len(inventories)==len(relevant)
  prior_stock=(initial if label=='hot'else boundary)['stock_cm'];total_in=0;total_out=0
  for row,budget,v in zip(relevant,parsed,inventories):
   assert row['t0']==clock and row['t1']>clock;clock=row['t1'];assert budget==[row[k]for k in('t0','t1',*BUDGET,'root_uptake_cm')]
   actual,potential,drought,oxygen=[row[k]for k in('root_uptake_cm',*BUDGET)];assert all(math.isfinite(x)and x>=0 for x in(actual,potential,drought,oxygen))and abs(potential-actual-drought-oxygen)<=1e-12 and oxygen==0
   assert 0<=row['maximum_component_residual_cm']<=1e-10 and abs(v[2]-prior_stock-row['in_cm']+row['out_cm'])<=1e-9;prior_stock=v[2];total_in+=row['in_cm'];total_out+=row['out_cm'];assert abs(v[3]-total_in)<=1e-12 and abs(v[4]-total_out)<=1e-12 and abs(v[2]-v[1]-v[3]+v[4])<=1e-9
  assert clock==1.002 and abs(prior_stock-final['stock_cm'])<=1e-12
  current=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='PHASE11_CROP'];assert current[-1][0:3]==[1,1,stage]and abs(current[-1][3]-lai)<=8*sys.float_info.epsilon*lai and current[-1][4]==30
  if label=='hot':
   views=current;windows=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='DAY11_SOURCE_DAY'];assert [v[4]for v in windows]==[.002,.8665,1.0]and [v[0]for v in windows]==[0,0,1];assert views[1][3]>views[0][3]and views[1][5]>views[0][5]and views[0][6]==views[1][6]==1.2
  routes.append(dict(mode=label,seconds=route['seconds'],limit_seconds=20))
 reference=json.loads(read('evidence/REFERENCE.json'));assert reference['returncode']==0 and not reference['censored']and reference['limit_seconds']==20 and reference['seconds']<=20;routes.append(dict(mode='reference',seconds=reference['seconds'],limit_seconds=20))
 original_id=struct.unpack_from('<q',read('reference/material.bin'),32)[0]
 for suffix,clock in[('-initial.bin',0),('-first.bin',.001),('-initial-window.bin',.002),('-boundary.bin',1),('',1.002)]:q.physical(read('evidence/reference.bin'+suffix),read('evidence/hot/native.bin'+suffix),original_id,meta['material']['material_id'],sum(v[4]<clock for v in windows))
 assert len(r['negatives'])==9 and all(n['refused']for n in r['negatives'])
 for n in r['negatives']:
  if n['label']=='source-regenerated-calendar':continue
  with zipfile.ZipFile(io.BytesIO(read('evidence/'+n['label']+'.zip')))as z:assert z.read('native.bin')==boundary_bytes and json.loads(z.read('record.json'))!=record
 return dict(producer=meta['source_head'],optimization=opt,native_sha256=H(hot),boundary_sha256=H(boundary_bytes),phase_views=views,original_source_windows=windows,accepted_intervals=len(rows),own_native_and_history_exact=True,all_source_balances_retained=True,maximum_component_residual_cm=max(t['maximum_component_residual_cm']for t in rows),refusals=9,routes=routes,native_calls=0,compiler_calls=0,complete=True)
