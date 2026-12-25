"""Mutable WOFOST/TSUM composition over verified normalized macro water."""
import argparse,csv,hashlib,json,math,os,re,struct,subprocess,sys,time,zipfile,zlib
from pathlib import Path
from datetime import date,timedelta
from macro_season13 import prepare as prepare_water,HOST as WATER_HOST,bound_source
from macro_v5_mapping import scalar,crop_table
from macro_project import ROOT,new_output,check_components,atomic_json,COMPONENTS
from native_inventory import read_native
from source_identity import source_commit
from biology_native14 import read_biology
SCHEMA='macro-v5-biology-season/1'
MODEL='SOURCE_BOUND_MUTABLE_MACRO_BIOLOGY14'
H=lambda b:hashlib.sha256(b).hexdigest()
HOST=tuple(dict.fromkeys((*WATER_HOST,'app/hybrid_water/macro_biology14.py','app/hybrid_water/macro_biology14_build.py','app/hybrid_water/biology_native14.py')))
SCALARS=['IDSL','DLO','DLC','TSUMEA','TSUMAM','KDIF','EFF','CFRDM','RELMF','CVR','CVS','CVL','CVO','Q10','RMR','RML','RMS','TBASE','RMO','PERDL','RGRLAI']
TABLES=['DTSMTB','AMAXTB','TMPFTB','TMNFTB','RFSETB','FRTB','FLTB','FSTB','FOTB','RDRRTB','RDRSTB','SLATB']

def prepare(path):
 path=Path(path).absolute();d=json.loads(path.read_bytes())
 if set(d)!={'schema','profile','provenance','water_season','biology_source','root_policy','first_crop_calendar_extension_days','maximum_caller_interval_days'}or d['schema']!=SCHEMA:raise ValueError('Explicit complete biology schema required')
 if d['profile']not in ('classic-WOFOST-Andelst-DVS-roots','fixed-IDEV2-Andelst-DVS-roots'):raise ValueError('Unsupported biological profile')
 if d['root_policy']!='registered-Andelst-DVS-root-Feddes-no-oxygen':raise ValueError('Explicit bounded rooting policy required')
 if d['provenance']['role']!='manufactured-verification':raise ValueError('Transferred component composition is not authentic field evidence')
 water_path,_=bound_source(path.parent,d['water_season']);water=prepare_water(water_path)
 source,raw=bound_source(path.parent,d['biology_source']);text=raw.decode('cp1252')
 mode=1 if d['profile'].startswith('classic-')else 2
 caller_step=d['maximum_caller_interval_days']
 if type(caller_step)not in(int,float)or caller_step!=(.001 if mode==1 else .002):raise ValueError('Explicit qualified prospective fixed caller step required')
 extension=d['first_crop_calendar_extension_days']
 if type(extension)is not int or not 0<=extension<=92:raise ValueError('Explicit bounded verification calendar extension required')
 if extension:
  calendar=[list(row)for row in water['calendar']]
  end=date.fromisoformat(calendar[0][1])+timedelta(days=extension)
  if len(calendar)>1 and end>=date.fromisoformat(calendar[1][0]):raise ValueError('Overlapping biological occurrence')
  calendar[0][1]=end.isoformat();calendar_raw=water['packets']['project-calendar.bin'];header=calendar_raw[:32];bounds=list(struct.unpack('<'+str((len(calendar_raw)-36)//8)+'d',calendar_raw[32:-4]));bounds[1]+=extension
  packet=header+struct.pack('<'+str(len(bounds))+'d',*bounds)
  water['packets']['project-calendar.bin']=packet+struct.pack('<I',zlib.crc32(packet));water['calendar']=calendar

 if mode==1 and scalar(text,'SWWOFOST')!=1:raise ValueError('Only existing classic SWWOFOST1 physiology is selected')
 if mode==2 and scalar(text,'IDEV')!=2:raise ValueError('Original IDEV2 parameter source required')
 sources=dict(water['sources']);sources[d['biology_source']['path']]=raw;sources[path.name]=path.read_bytes()
 crop=json.loads(water['sources'][water['document']['crop_projects'][0]['path']]);croptext=water['sources'][crop['inputs']['crop']['path']].decode('cp1252');swp=water['sources'][crop['inputs']['soil_controls']['path']].decode('cp1252')
 v=[]
 for name in SCALARS:
  if mode==2:v.append(scalar(text,name)if name in ('TSUMEA','TSUMAM','TBASE')else 0.)
  elif name in ('DLO','DLC')and scalar(text,'IDSL')==0:v.append(0.)
  else:v.append(scalar(text,name))
 storage=0.
 if re.search(r'(?mi)^\s*SSPA\s*=',text):storage=scalar(text,'SSPA')
 elif re.search(r'(?mi)^\s*SSPATB\s*=',text):
  if any(crop_table(text,'SSPATB')[1::2]):raise ValueError('Nonconstant storage area profile not in this contract')
 v += [scalar(text,'TDWI')if mode==1 else 0.,scalar(text,'SPAN')if mode==1 else 0.,scalar(text,'SSA')if mode==1 else 0.,storage,scalar(croptext,'SICCAPLAI'),scalar(text,'KDIR'),scalar(text,'KDIF'),scalar(swp,'LAT')]
 if not all(math.isfinite(x)for x in v)or len(v)!=29 or v[3]<=0 or v[4]<=0:raise ValueError('Finite complete biological parameters required')
 pack=lambda x:struct.pack('<'+str(len(x))+'d',*x)
 packet=struct.pack('<4q',51401,water['material']['material_id'],mode,12 if mode==1 else 0)+pack(v)
 def table(values):
  if not values or len(values)%2:raise ValueError('Complete source table required')
  return struct.pack('<q',len(values)//2)+pack(values[::2])+pack(values[1::2])
 if mode==1:
  for name in TABLES:packet+=table(crop_table(text,name))
 packet+=table(crop_table(croptext,'CFTB'));packet+=struct.pack('<I',zlib.crc32(packet))
 return dict(water,document14=d,mode14=mode,biology_parameters=v,sources=sources,packets={**water['packets'],'biology14.bin':packet},manifest_name14=path.name)

def make_bundle(path,out,opt,reuse=None):
 data=prepare(path);out=new_output(out,Path(path).parent);out.mkdir();(out/'source').mkdir()
 for name,raw in data['sources'].items():
  target=out/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 for name,raw in data['packets'].items():
  target=out/'input/native-input'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 from macro_biology14_build import build
 b=build(out/'native-build',opt,reuse);host={n:H((ROOT/n).read_bytes())for n in HOST}
 project=dict(schema=SCHEMA,material_id=data['material']['material_id'],complete_days=data['complete_days'],calendar=data['calendar'],profile=data['document14']['profile'],mode=data['mode14'],maximum_caller_interval_days=data['document14']['maximum_caller_interval_days'],native_input_files={n:H(v)for n,v in data['packets'].items()})
 r=dict(schema=SCHEMA,manifest_name=data['manifest_name14'],material=data['material'],project=project,sources={n:H(v)for n,v in data['sources'].items()},host_sources=host,build=b,host_source_head=source_commit(ROOT),native_limit_seconds=20)
 r['build_receipt_sha256']=H(json.dumps(b,sort_keys=True,allow_nan=False).encode())
 r['binding']=H(json.dumps(dict(project=project,sources=r['sources'],executable=b['executable_sha256'],host=host,build_receipt=r['build_receipt_sha256']),sort_keys=True).encode());atomic_json(out/'APPLICATION.json',r);return r

def verify_bundle(bundle):
 bundle=Path(bundle).resolve();r=json.loads((bundle/'APPLICATION.json').read_bytes());data=prepare(bundle/'source'/r['manifest_name']);b=r['build']
 from macro_biology14_build import verify_receipt14
 if r.get('build_receipt_sha256')!=H(json.dumps(b,sort_keys=True,allow_nan=False).encode()):raise ValueError('Changed coherent compiler receipt')
 verify_receipt14(b)
 if r['schema']!=SCHEMA or r['native_limit_seconds']!=20:raise ValueError('Unsupported biological bundle')
 project=dict(schema=SCHEMA,material_id=data['material']['material_id'],complete_days=data['complete_days'],calendar=data['calendar'],profile=data['document14']['profile'],mode=data['mode14'],maximum_caller_interval_days=data['document14']['maximum_caller_interval_days'],native_input_files={n:H(v)for n,v in data['packets'].items()})
 if r['project']!=project or r['material']!=data['material']or r['sources']!={n:H(v)for n,v in data['sources'].items()}or set(r['host_sources'])!=set(HOST):raise ValueError('Changed biology source/calendar/material binding')
 for name,raw in data['packets'].items():
  if(bundle/'input/native-input'/name).read_bytes()!=raw:raise ValueError('Changed regenerated biology or water packet '+name)
 for name,digest in r['host_sources'].items():
  if H((ROOT/name).read_bytes())!=digest:raise ValueError('Changed complete biological host '+name)
 for row in b['compile']:
  if H((ROOT/row['source']).read_bytes())!=row['source_sha256']:raise ValueError('Changed compiled biology source '+row['source'])
 exe=bundle/'native-build'/Path(b['executable']).name
 if not b['build_complete']or H(exe.read_bytes())!=b['executable_sha256']:raise ValueError('Changed/incomplete biological executable')
 if r['binding']!=H(json.dumps(dict(project=project,sources=r['sources'],executable=b['executable_sha256'],host=r['host_sources'],build_receipt=r['build_receipt_sha256']),sort_keys=True).encode()):raise ValueError('Changed biological bundle binding')
 return r,exe

def check_biology_header(payload,meta,day,expected=None):
 return read_biology(payload,meta,day,expected)

def read_biology_report(stdout):
 lines=re.findall(rb'BIOLOGY14_STATE\s+ACCEPTED\s+([^\r\n]+)',stdout)
 if len(lines)!=1:raise ValueError('Exactly one actual accepted crop receipt required')
 f=lines[0].decode().split();r=dict(day=int(float(f[0])),mode=int(f[1]),crop=int(f[2]),active=f[3]=='T',events=int(f[4]),dvs=float(f[5]),tsum=float(f[6]))
 if r['mode']==1:
  r.update(lai=float(f[7]),root=float(f[8]),stem=float(f[9]),storage=float(f[10]),leaf=float(f[11]),cohorts=int(f[12]),anthesis=f[13]=='T')
  for token in ('COHORTS','LEAF_AGE','SLA','TMIN_HISTORY','DEAD_RETAINED'):
   values=re.findall(rb'BIOLOGY14_'+token.encode()+rb'\s+([^\r\n]+)',stdout)
   values=[v for v in values if float(v.split()[0])==r['day']]
   if len(values)!=1:raise ValueError('Complete accepted biological continuation receipt required')
   names={'COHORTS':'leaf_biomass','LEAF_AGE':'leaf_age','SLA':'specific_leaf_area','TMIN_HISTORY':'minimum_temperature_history','DEAD_RETAINED':'retained_dead_biomass'}
   r[names[token]]=list(map(float,values[0].split()))[1:]
 return r

def joint_checkpoint(path,native,biology,record,replace=False):
 record=dict(record,native_sha256=H(native.read_bytes()),biology_sha256=H(biology.read_bytes()));path=Path(path)
 if path.exists()and not replace:raise ValueError('Joint checkpoint already exists')
 temporary=path.with_name(path.name+'.pending')
 with zipfile.ZipFile(temporary,'x',zipfile.ZIP_DEFLATED)as z:z.writestr('native.bin',native.read_bytes());z.writestr('biology.bin',biology.read_bytes());z.writestr('record.json',json.dumps(record,sort_keys=True,allow_nan=False)+'\n')
 with temporary.open('r+b')as f:f.flush();os.fsync(f.fileno())
 os.replace(temporary,path)

def run_application14(meta,exe,bundle,output,days=None,restart=None,checkpoints=(),diagnostic=""):
 """Shared orchestration after the owning public adapter verifies its bundle."""
 bundle=Path(bundle).resolve();output=new_output(output,bundle,*([restart]if restart else[]));last=meta['project']['complete_days']if days is None else days
 if not 1<=last<=meta['project']['complete_days']:raise ValueError('Requested endpoint is outside original period')
 biology=None;biopayload=None
 record=dict(binding=meta['binding'],day=0,origin_stock_cm=None,total_in_cm=0.0,total_out_cm=0.0,rows=[]);native=None;payload=None
 if restart:
  with zipfile.ZipFile(restart)as z:
   if set(z.namelist())!={'native.bin','biology.bin','record.json'}:raise ValueError('Incomplete restart capsule')
   payload=z.read('native.bin');biopayload=z.read('biology.bin');record=json.loads(z.read('record.json'))
  if record['binding']!=meta['binding']or H(payload)!=record['native_sha256']or not 0<record['day']<last or len(record['rows'])!=record['day']:raise ValueError('Wrong restart input/build/day/history binding')
 material=(bundle/'input/native-input/material.bin').read_bytes()
 if biopayload is not None:
  check_biology_header(biopayload,meta,record['day'],record['rows'][-1]['biology'])
  if H(biopayload)!=record['biology_sha256'] or H(biopayload)!=record['rows'][-1]['biology_sha256']:raise ValueError('Wrong complete biological native/history binding')
 def checkpoint(path,native,record,replace=False):joint_checkpoint(path,native,biology,record,replace)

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
 if payload is not None:
  native=output/'imported-native.bin';native.write_bytes(payload)
  biology=output/'imported-biology.bin';biology.write_bytes(biopayload)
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
  work=output/('day-'+str(day).zfill(4));work.mkdir();target=work/'native.bin';argv=[str(exe),str(bundle/'input/native-input'),str(native)if native else'-',str(target),str(meta['project']['material_id']),str(day),str(biology)if biology else'-',diagnostic,format(meta['project']['maximum_caller_interval_days'],'.17g')]
  with (work/'stdout').open('wb') as stdout_file, (work/'stderr').open('wb') as stderr_file:
   start=time.monotonic()
   p=subprocess.Popen(argv,stdout=stdout_file,stderr=stderr_file,env={**os.environ,'PATH':str(exe.parent)+os.pathsep+'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')})
   try:p.wait(timeout=max(0,20-(time.monotonic()-start)));c=dict(returncode=p.returncode,censored=False)
   except subprocess.TimeoutExpired:p.kill();p.wait();c=dict(returncode=None,censored=True)
   c.update(seconds=time.monotonic()-start,day=day,deadline_includes_process_creation=True,limit_seconds=20)
  atomic_json(work/'NATIVE_EXECUTION14.json',dict(c,argv=argv,binding=meta['binding']));result['day_routes'].append(c)
  if c['censored']or c['returncode']!=0 or c['seconds']>20:result['status']='NATIVE_CENSORED'if c['censored']else'NATIVE_REFUSED';persist();return result
  stdout=(work/'stdout').read_bytes()
  old=read_native((work/'native.bin-initial.bin').read_bytes(),material);new=read_native(target.read_bytes(),material)
  previous_biology=(work/'native.bin-crop-initial.bin').read_bytes();next_biology=work/'native.bin-crop.bin'
  check_biology_header(previous_biology,meta,day-1);check_biology_header(next_biology.read_bytes(),meta,day)
  if biology is not None and previous_biology!=biology.read_bytes():raise ValueError('Complete biological state changed at cold import')
  biology=next_biology
  biological=read_biology_report(stdout)
  check_biology_header(biology.read_bytes(),meta,day,biological)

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
  row=dict(day=day,revision=new['revision'],stocks_start_cm=old['stocks_cm'],stocks_end_cm=new['stocks_cm'],in_cm=ins,out_cm=outs,independent_residual_cm=residual,cumulative_residual_cm=cumulative,native_sha256=new['sha256'],components_cm=amounts,maximum_child_component_residual_cm=cv[-1])
  row.update(biology_initial_sha256=H(previous_biology),biology_sha256=H(biology.read_bytes()),biology=biological)
  record['biology_sha256']=H(biology.read_bytes())
  record['rows'].append(row);record['day']=day;native=target
  publish_row(row)
  checkpoint(output/'latest-accepted.zip',native,record,replace=True)
  if day in checkpoints:checkpoint(output/('accepted-day-'+str(day)+'.zip'),native,record)
  result.update(accepted_day=day,maximum_day_residual_cm=max(abs(x['independent_residual_cm'])for x in record['rows']),maximum_cumulative_residual_cm=max(abs(x['cumulative_residual_cm'])for x in record['rows']),final_native_sha256=new['sha256']);persist();print(json.dumps(dict(accepted_day=day,cumulative_residual_cm=cumulative,native_seconds=c['seconds'])),flush=True)
 result['status']='FULL_ORIGINAL_PERIOD_COMPLETED'if last==meta['project']['complete_days']else'EXPLICIT_PREFIX_COMPLETED';persist();return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--macro-v5-crop-project',action='store_true');g.add_argument('--macro-v5-crop-phase',action='store_true');p.add_argument('--full-seasons',required=True,action='store_true');p.add_argument('--macro-biology',required=True,choices=('wofost','tsum'));p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--kernel-opt',choices=('O0','O2'),default='O2');p.add_argument('--build-only',action='store_true');p.add_argument('--build-bundle',type=Path);p.add_argument('--reuse-record',type=Path);p.add_argument('--days',type=int);p.add_argument('--checkpoint-at',type=int,action='append',default=[]);p.add_argument('--restart',type=Path);p.add_argument('--diagnostic',choices=('reject-crop','reject-solver'),default='');a=p.parse_args(argv)
 mode=1 if a.macro_biology=='wofost'else 2
 if a.build_only:
  if a.input is None or a.build_bundle or a.restart or a.days:raise ValueError('Explicit biology source/build required')
  if mode!=prepare(a.input)['mode14']:raise ValueError('Selected profile differs from bound source')
  r=make_bundle(a.input,a.output,a.kernel_opt,a.reuse_record);print(json.dumps(dict(status='BUILD_COMPLETE',binding=r['binding'])));return 0
 if not a.build_bundle or a.input or a.reuse_record:raise ValueError('Verified complete biological bundle required')
 meta,exe=verify_bundle(a.build_bundle)
 if mode!=meta['project']['mode']:raise ValueError('Selected profile differs from bound bundle')
 existed=a.output.exists()
 try:r=run_application14(meta,exe,a.build_bundle,a.output,a.days,a.restart,a.checkpoint_at,a.diagnostic)
 except Exception as error:
  report=a.output/'RESULT.json'
  if not existed and report.is_file():
   failed=json.loads(report.read_bytes());failed.update(status='PUBLIC_APPLICATION_REFUSED',failure_type=type(error).__name__,failure_message=str(error));atomic_json(report,failed)
  raise
 return 0 if r['status']in ('FULL_ORIGINAL_PERIOD_COMPLETED','EXPLICIT_PREFIX_COMPLETED')else 1
if __name__=='__main__':raise SystemExit(main())
