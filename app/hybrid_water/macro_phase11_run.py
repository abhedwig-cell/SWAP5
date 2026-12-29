"""Atomic publication for the one selected first prescribed crop transition."""
import hashlib,json,math,os,subprocess,time,zipfile
from pathlib import Path
from macro_phase11 import verify
from macro_project import new_output,atomic_json
from macro_inventory_general07 import read_inventory
from macro_crop09_run import root_budget_valid,ROOT_BUDGET
from macro_v5_mapping import scalar
H=lambda b:hashlib.sha256(b).hexdigest();SCHEMA='macro-v5-crop-phase-history/1'
FIELDS={'t0','t1','root_uptake_cm','maximum_component_residual_cm','in_cm','out_cm',*ROOT_BUDGET}
def next_phase(data):
 d=data['document'];cycle=scalar(data['sources'][d['inputs']['crop']['path']].decode('cp1252'),'LCC')
 return dict(completed_days=1,development_stage=2/cycle)
def valid_history(record,meta,data,state,payload):
 if set(record)!={'schema','binding','native_sha256','rows','stocks_start_cm','stocks_end_cm','next_phase'}or record['schema']!=SCHEMA or record['binding']!=meta['binding']or record['native_sha256']!=H(payload)or record['next_phase']!=next_phase(data):raise ValueError('Wrong complete bound phase history')
 rows=record['rows'];clock=0
 if not isinstance(rows,list)or not rows or state['clock']!=1:raise ValueError('Exact first phase boundary required')
 for r in rows:
  if set(r)!=FIELDS or any(type(v)not in(int,float)or not math.isfinite(v)for v in r.values())or r['t0']!=clock or not r['t0']<r['t1']<=1 or not root_budget_valid(r)or not 0<=r['maximum_component_residual_cm']<=1e-10:raise ValueError('Changed accepted phase history')
  clock=r['t1']
 if clock!=1 or record['stocks_end_cm']!=state['stocks_cm']or not isinstance(record['stocks_start_cm'],list)or len(record['stocks_start_cm'])!=4 or any(type(v)not in(int,float)or not math.isfinite(v)for v in record['stocks_start_cm']):raise ValueError('Wrong phase history stocks/clocks')
 if abs(sum(record['stocks_end_cm'])-sum(record['stocks_start_cm'])-sum(r['in_cm']-r['out_cm']for r in rows))>1e-9:raise ValueError('Unbalanced phase history')
def run(bundle,output,restart=None):
 bundle=Path(bundle).resolve();meta,data,exe=verify(bundle);output=new_output(output,bundle,*([restart]if restart else[]));record=None;payload=None
 if restart:
  with zipfile.ZipFile(restart)as z:
   if set(z.namelist())!={'native.bin','record.json'}:raise ValueError('Incomplete phase checkpoint')
   payload=z.read('native.bin');record=json.loads(z.read('record.json'))
  state=read_inventory(payload,data['typed']);valid_history(record,meta,data,state,payload)
 output.mkdir();native=output/'imported-native.bin'
 if payload is not None:native.write_bytes(payload)
 prefix=output/'native.bin';argv=[str(exe),'cold'if restart else'hot',str(bundle),str(prefix),str(meta['material']['material_id']),str(native)if restart else'-'];start=time.monotonic()
 try:
  q=subprocess.run(argv,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')});route=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
 except subprocess.TimeoutExpired as e:route=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
 route.update(argv=argv,seconds=time.monotonic()-start,limit_seconds=20);(output/'stdout').write_bytes(route['stdout'].encode());(output/'stderr').write_bytes(route['stderr'].encode());result=dict(status='PHASE_NATIVE_REFUSED_OR_CENSORED',binding=meta['binding'],route=route);atomic_json(output/'RESULT.json',result)
 if route['returncode']!=0 or route['censored']or route['seconds']>20:return 1
 initial=read_inventory(Path(str(prefix)+'-initial.bin').read_bytes(),data['typed']);final=read_inventory(prefix.read_bytes(),data['typed'])
 if restart and Path(str(prefix)+'-initial.bin').read_bytes()!=payload:raise ValueError('Own boundary native differs')
 roots=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='CROP09_ROOT'];budgets=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='CROP10_ROOT_BUDGET'];inventories=[list(map(float,l.split()[1:]))for l in route['stdout'].splitlines()if l.split()and l.split()[0]=='PUBLIC_INVENTORY']
 if len(roots)!=len(budgets)or len(roots)!=len(inventories)or not roots:raise ValueError('Incomplete coupled phase receipts')
 newrows=[];clock=initial['clock']
 for r,b,v in zip(roots,budgets,inventories):
  if len(r)!=6 or len(b)!=6 or len(v)!=6 or not all(math.isfinite(x)for x in r+b+v)or b[:2]!=r[:2]or b[5]!=r[2]or r[0]!=clock or not r[0]<r[1]or not 0<=r[3]<=1e-10 or abs(v[2]-v[1]-v[3]+v[4])>1e-9:raise ValueError('Invalid physical phase receipt')
  row=dict(zip(ROOT_BUDGET,b[2:5]),t0=r[0],t1=r[1],root_uptake_cm=r[2],maximum_component_residual_cm=r[3],in_cm=r[4],out_cm=r[5]);clock=r[1]
  if not root_budget_valid(row):raise ValueError('Invalid accepted phase root budget')
  newrows.append(row)
 if clock!=final['clock']or clock!=1.002:raise ValueError('Incomplete selected phase endpoint')
 if record is None:record=dict(schema=SCHEMA,binding=meta['binding'],rows=[],stocks_start_cm=initial['stocks_cm'])
 record['rows']+=newrows;record.update(native_sha256=H(prefix.read_bytes()),stocks_end_cm=final['stocks_cm'],next_phase=next_phase(data))
 if abs(sum(record['stocks_end_cm'])-sum(record['stocks_start_cm'])-sum(r['in_cm']-r['out_cm']for r in record['rows']))>1e-9:raise ValueError('Independent full phase-period balance')
 if not restart:
  body=Path(str(prefix)+'-boundary.bin').read_bytes();boundary=read_inventory(body,data['typed']);checkpoint={**record,'native_sha256':H(body),'rows':[r for r in record['rows']if r['t1']<=1],'stocks_end_cm':boundary['stocks_cm']};valid_history(checkpoint,meta,data,boundary,body)
  with zipfile.ZipFile(output/'accepted-boundary.zip','x',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('native.bin',body);z.writestr('record.json',json.dumps(checkpoint,sort_keys=True))
 atomic_json(output/'accepted-history.json',json.loads(json.dumps(record,sort_keys=True)));result.update(status='FIRST_SOURCE_CROP_PHASE_COMPLETED',complete=True,initial=initial,final=final,next_phase=record['next_phase']);atomic_json(output/'RESULT.json',result);return 0
