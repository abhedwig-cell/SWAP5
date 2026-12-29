"""Bounded source-window publication on the active production crop/root route."""
import hashlib,json,math,os,subprocess,time,zipfile
from pathlib import Path
from macro_crop09 import verify
from macro_project import new_output,atomic_json
from macro_inventory_general07 import read_inventory
H=lambda b:hashlib.sha256(b).hexdigest()
HISTORY_SCHEMA='macro-v5-crop-history/2'
ROOT_BUDGET=('root_potential_cm','root_drought_reduction_cm','root_oxygen_reduction_cm')


def root_budget_valid(row):
 values=[row[k]for k in('root_uptake_cm',*ROOT_BUDGET)]
 return all(type(x)in(int,float)and math.isfinite(x)and x>=0 for x in values)and abs(values[1]-values[0]-values[2]-values[3])<=1e-12


def run(bundle,output,restart=None):
 bundle=Path(bundle).resolve();meta,data,exe=verify(bundle);output=new_output(output,bundle,*([restart]if restart else[]));native=None;record=dict(schema=HISTORY_SCHEMA,binding=meta['binding'],rows=[])
 if len(meta['interval_ends_day'])!=2:raise ValueError('This bounded profile requires two explicit interval endpoints')
 if restart:
  with zipfile.ZipFile(restart)as z:
   if set(z.namelist())!={'native.bin','record.json'}:raise ValueError('Incomplete compound restart')
   payload=z.read('native.bin');record=json.loads(z.read('record.json'))
  state=read_inventory(payload,data['typed'])
  if record['binding']!=meta['binding']or record['native_sha256']!=H(payload)or state['clock']!=meta['interval_ends_day'][0]or len(record['rows'])!=1:raise ValueError('Wrong own source/build/native clock/history binding')
  row=record['rows'][0]
  if set(record)!={'schema','binding','rows','native_sha256'}or record['schema']!=HISTORY_SCHEMA or set(row)!={'t0','t1','root_uptake_cm','maximum_component_residual_cm','stocks_start_cm','stocks_end_cm','in_cm','out_cm',*ROOT_BUDGET}:raise ValueError('Exact versioned own history fields required')
  if row['t0']!=0 or row['t1']!=state['clock']or any(not isinstance(row[k],list)or len(row[k])!=4 for k in ('stocks_start_cm','stocks_end_cm')):raise ValueError('Wrong own history clocks/stocks')
  values=[*row['stocks_start_cm'],*row['stocks_end_cm'],row['root_uptake_cm'],row['maximum_component_residual_cm'],row['in_cm'],row['out_cm']]
  if any(type(x)not in(int,float)or not math.isfinite(x)for x in values)or not root_budget_valid(row)or not 0<=row['maximum_component_residual_cm']<=1e-10 or row['stocks_end_cm']!=state['stocks_cm']or abs(sum(row['stocks_end_cm'])-sum(row['stocks_start_cm'])-row['in_cm']+row['out_cm'])>1e-9:raise ValueError('Unbalanced or changed own accepted history')
 output.mkdir()
 if restart:native=output/'imported-native.bin';native.write_bytes(payload)
 prefix=output/'native.bin';argv=[str(exe),'cold'if restart else'two',str(bundle),str(prefix),str(meta['material']['material_id']),str(native)if native else'-',*map(str,meta['interval_ends_day'])];start=time.monotonic()
 try:
  q=subprocess.run(argv,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')});route=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
 except subprocess.TimeoutExpired as e:route=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
 route.update(argv=argv,seconds=time.monotonic()-start,limit_seconds=20);(output/'stdout').write_text(route['stdout']);(output/'stderr').write_text(route['stderr']);result=dict(status='NATIVE_REFUSED_OR_CENSORED',binding=meta['binding'],route=route);atomic_json(output/'RESULT.json',result)
 if route['returncode']!=0 or route['censored']or route['seconds']>20:return 1
 initial=read_inventory(Path(str(prefix)+'-initial.bin').read_bytes(),data['typed']);final=read_inventory(prefix.read_bytes(),data['typed'])
 if native is not None and Path(str(prefix)+'-initial.bin').read_bytes()!=native.read_bytes():raise ValueError('Complete own compound state differs')
 inventories=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='PUBLIC_INVENTORY'];roots=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='CROP09_ROOT']
 budgets=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='CROP10_ROOT_BUDGET']
 if len(inventories)!=(1 if restart else 2)or len(roots)!=len(inventories)or len(budgets)!=len(roots):raise ValueError('Incomplete source/uptake inventory receipts')
 first_state=read_inventory(Path(str(prefix)+'-first.bin').read_bytes(),data['typed'])
 before_states=[initial]if restart else[initial,first_state]
 after_states=[final]if restart else[first_state,final]
 for v,root,budget,before_state,after_state in zip(inventories,roots,budgets,before_states,after_states):
  if len(v)!=6 or len(root)!=6 or len(budget)!=6 or not all(math.isfinite(x)for x in v+root+budget)or root[2]<0 or budget[:2]!=root[:2]or budget[5]!=root[2]or not root_budget_valid(dict(zip(ROOT_BUDGET,budget[2:5]),root_uptake_cm=root[2]))or not 0<=root[3]<=1e-10 or abs(v[2]-v[1]-v[3]+v[4])>1e-9:raise ValueError('Invalid actual root or total/component inventory')
  if root[0]!=before_state['clock']or root[1]!=after_state['clock']or abs(after_state['stock_cm']-before_state['stock_cm']-root[4]+root[5])>1e-9:raise ValueError('Independent physical interval differs')
  record['rows'].append(dict(zip(ROOT_BUDGET,budget[2:5]),t0=root[0],t1=root[1],root_uptake_cm=root[2],maximum_component_residual_cm=root[3],stocks_start_cm=before_state['stocks_cm'],stocks_end_cm=after_state['stocks_cm'],in_cm=root[4],out_cm=root[5]))
 if final['clock']!=meta['interval_ends_day'][-1]:raise ValueError('Incomplete physical endpoint')
 if not restart:
  first=Path(str(prefix)+'-first.bin').read_bytes();first_state=read_inventory(first,data['typed']);assert first_state['clock']==meta['interval_ends_day'][0]
  checkpoint=dict(schema=HISTORY_SCHEMA,binding=meta['binding'],rows=record['rows'][:1],native_sha256=H(first))
  with zipfile.ZipFile(output/'accepted-first.zip','x',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('native.bin',first);z.writestr('record.json',json.dumps(checkpoint,sort_keys=True))
 record['native_sha256']=final['sha256'];atomic_json(output/'accepted-history.json',json.loads(json.dumps(record,sort_keys=True)));result.update(status='SOURCE_WINDOW_COMPLETED',initial=initial,final=final,actual_root_uptake_cm=sum(r['root_uptake_cm']for r in record['rows']),complete=True);atomic_json(output/'RESULT.json',result);return 0
