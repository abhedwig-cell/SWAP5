"""Explicit public v5 water project on the normal SWAP5 launcher and FMR kernel."""
from source_identity import source_commit
import argparse,csv,hashlib,io,json,math,os,re,shutil,struct,subprocess,sys,time,zipfile,zlib
from datetime import date
from pathlib import Path
from macro_v5_mapping import ENVELOPE,scalar,crop_table,date_pairs
from macro_public08 import prepare
from fortran_build import build
from native_inventory import read_native
ROOT=Path(__file__).resolve().parents[2];MODEL='MACRO_V5_ANDELST_WATER';H=lambda b:hashlib.sha256(b).hexdigest()
COMPONENTS=('matrix_storage_change','macropore_storage_change','matrix_internal_transfer','macropore_internal_transfer','matrix_surface','matrix_bottom','matrix_lateral_minus_root_drain','macropore_surface','macropore_bottom_out','macropore_external_out')

def atomic_json(path,value):
 path=Path(path);temporary=path.with_name(path.name+'.pending')
 with temporary.open('x',encoding='utf-8')as f:
  json.dump(value,f,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.replace(temporary,path)

def new_output(path,*inputs):
 path=Path(path).resolve()
 if path.exists()or path==ROOT or ROOT in path.parents:raise ValueError('New external output directory required')
 for item in inputs:
  source=Path(item).resolve()
  if path==source or path in source.parents or source in path.parents:raise ValueError('Output overlaps a live input')
 return path

def check_components(amounts,before,after,maximum):
 if len(amounts)!=10 or not all(math.isfinite(x)for x in[*amounts,maximum])or not 0<=maximum<=1e-10:raise ValueError('Invalid accepted component balances')
 if any(abs(amounts[i]-after[i]+before[i])>1e-9 for i in range(2))or abs(amounts[0]-amounts[2]-sum(amounts[4:7]))>1e-9 or abs(amounts[1]-amounts[3]-amounts[7]+sum(amounts[8:10]))>1e-9 or abs(sum(amounts[2:4]))>1e-9:raise ValueError('Unbalanced separate matrix/macropore receipt')
def crop_packet(data,name,material_id):
 swp=data['swap.swp'].decode('cp1252');crop=data[name+'.crp'].decode('cp1252');bbc=data['swap.bbc'].decode('cp1252');drain=data['swap.dra'].decode('cp1252')
 if scalar(crop,'IDEV')!=1:raise ValueError('Public macro water profile requires original IDEV1')
 tables=[crop_table(crop,k)for k in('CFTB','LAITB','RDTB','RDCTB')];values=[scalar(swp,'RDS'),scalar(crop,'KDIR'),scalar(crop,'KDIF'),scalar(crop,'SICCAPLAI'),scalar(crop,'SICACT')]
 values += [scalar(crop,k)for k in('HLIM3H','HLIM3L','HLIM4','ADCRH','ADCRL')]
 bt,bh=date_pairs(bbc);dt,dh=date_pairs(drain);values += [scalar(bbc,'RIMLAY'),scalar(bbc,'HDRAIN'),scalar(drain,'DRARES1'),scalar(drain,'INFRES1'),100*scalar(drain,'L1'),scalar(drain,'ZBOTDR1')]
 pack=lambda x:struct.pack('<'+str(len(x))+'d',*x)
 raw=struct.pack('<8q',int(scalar(crop,'LCC')),*[len(x)//2 for x in tables],len(bt),len(dt),material_id)+pack(values)+b''.join(pack(x)for x in tables)+pack(bt)+pack(bh)+pack(dt)+pack(dh)
 return raw+struct.pack('<I',zlib.crc32(raw))
def prepare_project(directory,destination):
 directory=Path(directory).resolve();dest=Path(destination);envelope=json.loads(ENVELOPE.read_text());paths=[directory,*directory.rglob('*')]
 if any(p.is_symlink()or p.is_junction()for p in paths):raise ValueError('Regular immutable input files required')
 data={p.relative_to(directory).as_posix():p.read_bytes()for p in paths[1:]if p.is_file()}
 if {k:H(v)for k,v in data.items()}!=envelope['original_inputs']:raise ValueError('Project differs from the original registered Andelst input')
 swp=data['swap.swp'].decode('cp1252');entries=re.findall(r"(?m)^\s*(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+'([^']+)'\s+(\d+)\s*(?:!.*)?$",swp)
 if not entries or any(kind!='1'for _,_,_,kind in entries):raise ValueError('Unsupported original crop calendar')
 begin=date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\S+)',swp)[1]);end=date.fromisoformat(re.search(r'(?mi)^\s*TEND\s*=\s*(\S+)',swp)[1]);horizon=(end-begin).days+1
 view=data['swap.swp'].replace(b'  SWHEA = 1 ',b'  SWHEA = 0 ',1)
 if H(view)!=envelope['projected_swp_sha256']or view.replace(b'  SWHEA = 0 ',b'  SWHEA = 1 ',1)!=data['swap.swp']:raise ValueError('Water execution-view inverse failed')
 dest.mkdir(parents=True,exist_ok=False);source=dest/'water-view';source.mkdir()
 for name,body in data.items():
  p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(view if name=='swap.swp'else body)
 declaration={k:envelope[k]for k in('physical_operator','active_v5_sorptivity','projection')};mapped=prepare(source,declaration,dest/'native-input')
 bounds=[]
 for i,(start,stop,name,_)in enumerate(entries,1):
  raw=crop_packet(data,name,mapped.material_id)
  if i==1 and raw!=mapped.crop_packet:raise ValueError('Original first crop packet differs from admitted mapper')
  (dest/'native-input'/('crop-'+str(i)+'.bin')).write_bytes(raw);bounds += [(date.fromisoformat(start)-date(1899,12,31)).days,(date.fromisoformat(stop)-date(1899,12,31)).days]
 raw=struct.pack('<4q',506061,mapped.material_id,len(entries),horizon)+struct.pack('<'+str(len(bounds))+'d',*bounds);raw+=struct.pack('<I',zlib.crc32(raw));(dest/'native-input/project-calendar.bin').write_bytes(raw)
 receipt=dict(model=MODEL,material_id=mapped.material_id,original_inputs={k:H(v)for k,v in data.items()},execution_projection=envelope['projection'],source_unchanged=True,calendar=entries,complete_days=horizon,native_input_files={p.relative_to(dest/'native-input').as_posix():H(p.read_bytes())for p in(dest/'native-input').rglob('*')if p.is_file()})
 (dest/'PROJECT.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
def verify_bundle(bundle):
 bundle=Path(bundle).resolve();r=json.loads((bundle/'APPLICATION.json').read_text());b=r['build'];project=r['project'];exe=Path(b['executable'])
 if not b['build_complete']or H(exe.read_bytes())!=b['executable_sha256']:raise ValueError('Incomplete or changed executable')
 for row in b['compile']:
  if H((ROOT/row['source']).read_bytes())!=row['source_sha256']:raise ValueError('Build source differs: '+row['source'])
 for name,digest in project['native_input_files'].items():
  if H((bundle/'input/native-input'/name).read_bytes())!=digest:raise ValueError('Project input differs: '+name)
 for name,digest in r['host_sources'].items():
  if H((ROOT/name).read_bytes())!=digest:raise ValueError('Public host differs: '+name)
 if H(json.dumps(dict(project=project,executable=b['executable_sha256'],host=r['host_sources']),sort_keys=True).encode())!=r['binding']:raise ValueError('Application binding differs')
 return r,exe
def make_bundle(directory,input,opt,reuse=None):
 directory=new_output(directory,input)
 project=prepare_project(input,directory/'input');b=build(directory/'native-build',opt,reuse)
 names=['tools/solute/run_water.py']+['app/hybrid_water/'+n for n in('macro_project.py','source_identity.py','native_inventory.py','fortran_build.py','macro_public08.py','macro_v5_mapping.py','macro_v5_envelope07.json')]
 host={n:H((ROOT/n).read_bytes())for n in names};r=dict(model=MODEL,project=project,build=b,host_sources=host,host_source_head=source_commit(ROOT));r['binding']=H(json.dumps(dict(project=project,executable=b['executable_sha256'],host=host),sort_keys=True).encode());(directory/'APPLICATION.json').write_text(json.dumps(r,indent=2)+'\n');return r
def checkpoint(path,native,record,replace=False):
 payload=native.read_bytes();record=dict(record,native_sha256=H(payload))
 path=Path(path)
 if path.exists()and not replace:raise ValueError('Checkpoint already exists')
 temporary=path.with_name(path.name+'.pending')
 with zipfile.ZipFile(temporary,'x',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('native.bin',payload);z.writestr('record.json',json.dumps(record,sort_keys=True,allow_nan=False)+'\n')
 with temporary.open('r+b')as f:f.flush();os.fsync(f.fileno())
 os.replace(temporary,path)
def run_application(bundle,output,days=None,restart=None,checkpoints=()):
 meta,exe=verify_bundle(bundle)
 return run_verified_application(meta,exe,bundle,output,days,restart,checkpoints)

def run_verified_application(meta,exe,bundle,output,days=None,restart=None,checkpoints=()):
 """Shared orchestration after the owning public adapter verifies its bundle."""
 bundle=Path(bundle).resolve();output=new_output(output,bundle,*([restart]if restart else[]));last=meta['project']['complete_days']if days is None else days
 if not 1<=last<=meta['project']['complete_days']:raise ValueError('Requested endpoint is outside original period')
 record=dict(binding=meta['binding'],day=0,origin_stock_cm=None,total_in_cm=0.0,total_out_cm=0.0,rows=[]);native=None;payload=None
 if restart:
  with zipfile.ZipFile(restart)as z:
   if set(z.namelist())!={'native.bin','record.json'}:raise ValueError('Incomplete restart capsule')
   payload=z.read('native.bin');record=json.loads(z.read('record.json'))
  if record['binding']!=meta['binding']or H(payload)!=record['native_sha256']or not 0<record['day']<last or len(record['rows'])!=record['day']:raise ValueError('Wrong restart input/build/day/history binding')
 material=(bundle/'input/native-input/material.bin').read_bytes()
 if payload is not None:
  state=read_native(payload,material)
  if type(record['day'])is not int or state['clock']!=record['day']:raise ValueError('Restart physical/output clocks differ')
  total_in=0.0;total_out=0.0;previous=None;origin=record['origin_stock_cm']
  for i,row in enumerate(record['rows'],1):
   if row['day']!=i or len(row['stocks_start_cm'])!=4 or len(row['stocks_end_cm'])!=4 or not all(math.isfinite(x)for x in[*row['stocks_start_cm'],*row['stocks_end_cm'],row['in_cm'],row['out_cm']]):raise ValueError('Invalid accepted output history')
   check_components(row['components_cm'],row['stocks_start_cm'],row['stocks_end_cm'],row['maximum_child_component_residual_cm'])
   if previous is not None and row['stocks_start_cm']!=previous:raise ValueError('Interrupted stock history')
   if i==1 and sum(row['stocks_start_cm'])!=origin:raise ValueError('Wrong original-initial history')
   total_in+=row['in_cm'];total_out+=row['out_cm'];res=sum(row['stocks_end_cm'])-sum(row['stocks_start_cm'])-row['in_cm']+row['out_cm'];cum=sum(row['stocks_end_cm'])-origin-total_in+total_out
   if abs(res)>1e-9 or abs(cum)>1e-9:raise ValueError('Unbalanced accepted output history')
   previous=row['stocks_end_cm']
  if previous!=state['stocks_cm']or record['rows'][-1]['native_sha256']!=state['sha256']or total_in!=record['total_in_cm']or total_out!=record['total_out_cm']:raise ValueError('Native and cumulative history differ')
 output.mkdir(parents=True,exist_ok=False)
 if payload is not None:native=output/'imported-native.bin';native.write_bytes(payload)
 result=dict(model=MODEL,status='RUNNING',requested_days=last,accepted_day=record['day'],binding=meta['binding'],native_limit_seconds=20,day_routes=[])
 def persist():atomic_json(output/'RESULT.json',result)
 def publish_row(row):
  with(output/'daily.jsonl').open('a')as f:f.write(json.dumps(row,allow_nan=False)+'\n')
  flat=dict(day=row['day'],revision=row['revision'],**{name+'_start_cm':row['stocks_start_cm'][i]for i,name in enumerate(('matrix','macropore','pond','canopy'))},**{name+'_end_cm':row['stocks_end_cm'][i]for i,name in enumerate(('matrix','macropore','pond','canopy'))},in_cm=row['in_cm'],out_cm=row['out_cm'],independent_residual_cm=row['independent_residual_cm'],cumulative_residual_cm=row['cumulative_residual_cm'])
  flat.update({name+'_cm':row['components_cm'][i]for i,name in enumerate(COMPONENTS)})
  flat['maximum_child_component_residual_cm']=row['maximum_child_component_residual_cm']
  csv_path=output/'daily.csv';fresh=not csv_path.exists()
  with csv_path.open('a',newline='')as f:
   writer=csv.DictWriter(f,fieldnames=list(flat))
   if fresh:writer.writeheader()
   writer.writerow(flat)
 for row in record['rows']:publish_row(row)
 if native is not None:checkpoint(output/'latest-accepted.zip',native,record)
 persist()
 for day in range(record['day']+1,last+1):
  work=output/('day-'+str(day).zfill(4));work.mkdir();target=work/'native.bin';argv=[str(exe),str(bundle/'input/native-input'),str(native)if native else'-',str(target),str(meta['project']['material_id']),str(day)];start=time.monotonic()
  p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PATH':str(exe.parent)+os.pathsep+'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')})
  try:stdout,stderr=p.communicate(timeout=max(0,20-(time.monotonic()-start)));c=dict(returncode=p.returncode,censored=False)
  except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();c=dict(returncode=None,censored=True)
  c.update(seconds=time.monotonic()-start,day=day,deadline_includes_process_creation=True,limit_seconds=20);(work/'stdout').write_bytes(stdout);(work/'stderr').write_bytes(stderr);result['day_routes'].append(c)
  if c['censored']or c['returncode']!=0 or c['seconds']>20:result['status']='NATIVE_CENSORED'if c['censored']else'NATIVE_REFUSED';persist();return result
  old=read_native((work/'native.bin-initial.bin').read_bytes(),material);new=read_native(target.read_bytes(),material)
  if native is not None and old['sha256']!=H(native.read_bytes()):raise ValueError('Imported owner changed before the first solve')
  lines=re.findall(r'PROJECT_INVENTORY\s+([^\r\n]+)',stdout.decode());
  if len(lines)!=1:raise ValueError('Missing complete daily inventory')
  values=list(map(float,lines[0].split()));t0,t1=values[:2];before,after=values[2:6],values[6:10];ins,outs,reported=values[10:13]
  if len(values)!=13 or not all(math.isfinite(x)for x in values):raise ValueError('Invalid daily flux or stock receipt')
  component_lines=re.findall(r'PROJECT_COMPONENTS\s+([^\r\n]+)',stdout.decode())
  if len(component_lines)!=1:raise ValueError('Missing accepted component balances')
  cv=list(map(float,component_lines[0].split()))
  if len(cv)!=13 or not all(math.isfinite(x)for x in cv)or cv[:2]!=[t0,t1]or not 0<=cv[-1]<=1e-10:raise ValueError('Invalid accepted component balances')
  amounts=cv[2:12]
  check_components(amounts,old['stocks_cm'],new['stocks_cm'],cv[-1])
  if t0!=day-1 or t1!=day or old['clock']!=t0 or new['clock']!=t1 or any(abs(x-y)>1e-10 for x,y in zip(before,old['stocks_cm']))or any(abs(x-y)>1e-10 for x,y in zip(after,new['stocks_cm'])):raise ValueError('Native and daily ledger mismatch')
  residual=new['stock_cm']-old['stock_cm']-ins+outs
  if abs(residual)>1e-9:raise ValueError('Independent day balance failed')
  if record['origin_stock_cm']is None:record['origin_stock_cm']=old['stock_cm']
  record['total_in_cm']+=ins;record['total_out_cm']+=outs;cumulative=new['stock_cm']-record['origin_stock_cm']-record['total_in_cm']+record['total_out_cm']
  if abs(cumulative)>1e-9:raise ValueError('Independent original-initial balance failed')
  row=dict(day=day,revision=new['revision'],stocks_start_cm=old['stocks_cm'],stocks_end_cm=new['stocks_cm'],in_cm=ins,out_cm=outs,independent_residual_cm=residual,cumulative_residual_cm=cumulative,native_sha256=new['sha256'],components_cm=amounts,maximum_child_component_residual_cm=cv[-1]);record['rows'].append(row);record['day']=day;native=target
  publish_row(row)
  checkpoint(output/'latest-accepted.zip',native,record,replace=True)
  if day in checkpoints:checkpoint(output/('accepted-day-'+str(day)+'.zip'),native,record)
  result.update(accepted_day=day,maximum_day_residual_cm=max(abs(x['independent_residual_cm'])for x in record['rows']),maximum_cumulative_residual_cm=max(abs(x['cumulative_residual_cm'])for x in record['rows']),final_native_sha256=new['sha256']);persist();print(json.dumps(dict(accepted_day=day,cumulative_residual_cm=cumulative,native_seconds=c['seconds'])),flush=True)
 result['status']='FULL_ORIGINAL_PERIOD_COMPLETED'if last==meta['project']['complete_days']else'EXPLICIT_PREFIX_COMPLETED';persist();return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--macro-v5-water',action='store_true',required=True);p.add_argument('--model',choices=[MODEL],default=MODEL);p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--kernel-opt',choices=['O0','O2'],default='O2');p.add_argument('--build-only',action='store_true');p.add_argument('--build-bundle',type=Path);p.add_argument('--reuse-record',type=Path);p.add_argument('--days',type=int);p.add_argument('--checkpoint-at',type=int,action='append',default=[]);p.add_argument('--restart',type=Path);a=p.parse_args(argv)
 if a.build_only:
  if a.input is None or a.build_bundle or a.restart or a.days:raise ValueError('Build requires original input and a new external output')
  r=make_bundle(a.output,a.input,a.kernel_opt,a.reuse_record);print(json.dumps(dict(status='BUILD_COMPLETE',binding=r['binding'])));return 0
 if a.build_bundle is None:raise ValueError('Run requires a verified --build-bundle')
 if a.input or a.reuse_record:raise ValueError('Input belongs to the verified build bundle')
 existed=a.output.exists()
 try:r=run_application(a.build_bundle,a.output,a.days,a.restart,a.checkpoint_at)
 except Exception as error:
  report=a.output/'RESULT.json'
  if not existed and report.is_file():
   failed=json.loads(report.read_text());failed.update(status='PUBLIC_APPLICATION_REFUSED',failure_type=type(error).__name__,failure_message=str(error));atomic_json(report,failed)
  raise
 return 0 if r['status']in('FULL_ORIGINAL_PERIOD_COMPLETED','EXPLICIT_PREFIX_COMPLETED')else 1
if __name__=='__main__':raise SystemExit(main())
