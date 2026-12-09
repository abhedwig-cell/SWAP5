"""Explicit source-bound normalized water projects on the existing FMR kernel."""
import argparse,csv,hashlib,json,math,os,struct,subprocess,sys,time,zipfile,zlib
from pathlib import Path,PurePosixPath
from macro_material_general07 import prepare_material,verify_prepared_material
from macro_inventory_general07 import read_inventory
from macro_project import atomic_json,new_output,check_components

ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
SCHEMA='macro-v5-project/1'
FIELDS=('t0_day','t1_day','top_flux_cm_day','bottom_flux_cm_day','net_rain_cm_day',
        'root_extraction_cm_day','subsurface_irrigation_cm_day','matrix_drainage_cm_day')
HOST=('tools/solute/run_water.py','app/hybrid_water/macro_project08.py',
      'app/hybrid_water/macro_project08_build.py','app/hybrid_water/macro_project.py',
      'app/hybrid_water/macro_material_general07.py','app/hybrid_water/macro_inventory_general07.py',
      'app/hybrid_water/fortran_build.py')


def keys(d,expected):
 if not isinstance(d,dict)or set(d)!=set(expected):raise ValueError('Exact explicit fields required: '+','.join(expected))


def parse(body):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('Duplicate JSON field '+k)
   d[k]=v
  return d
 def constant(value):raise ValueError('Nonfinite JSON constant '+value)
 return json.loads(body.decode('utf-8'),object_pairs_hook=pairs,parse_constant=constant)


def finite(x):return type(x)in(int,float)and math.isfinite(x)


def load_project(path):
 path=Path(path).absolute()
 if any(p.is_symlink()or p.is_junction()for p in(path,*path.parents)):raise ValueError('Regular source manifest path required')
 path=path.resolve();root=path.parent
 if not path.is_file()or path.is_symlink()or path.stat().st_size>4194304:raise ValueError('Regular bounded project manifest required')
 raw=path.read_bytes();d=parse(raw);keys(d,('schema','provenance','inputs','tile_id','numerical_profile'))
 if d['schema']!=SCHEMA or d['numerical_profile']!='original-macro-core':raise ValueError('Unsupported project or numerical profile')
 keys(d['provenance'],('role','reference'))
 if d['provenance']['role']not in('source-transfer','manufactured-verification')or not isinstance(d['provenance']['reference'],str)or not d['provenance']['reference'].strip():raise ValueError('Explicit source role/reference required')
 if type(d['tile_id'])is not int or not 0<d['tile_id']<2**63:raise ValueError('Positive int64 tile identity required')
 keys(d['inputs'],('material','initial','boundary','forcing'));sources={'project.json':raw};documents={}
 for kind,row in d['inputs'].items():
  keys(row,('path','sha256'));name=row['path']
  if not isinstance(name,str)or '\\'in name or ':'in name or name=='project.json':raise ValueError('Relative source file path required')
  rel=PurePosixPath(name)
  if rel.is_absolute()or any(p in('','..','.')for p in name.split('/'))or name in sources:raise ValueError('Nonoverlapping source files inside project required')
  source=root.joinpath(*rel.parts)
  for part in(source,*source.parents):
   if part.is_symlink()or part.is_junction():raise ValueError('Regular source paths required')
   if part==root:break
  if not source.is_file()or not source.resolve().is_relative_to(root)or source.stat().st_size>4194304:raise ValueError('Source file unavailable/outside project/too large')
  body=source.read_bytes()
  if H(body)!=row['sha256']:raise ValueError('Source hash differs: '+kind)
  sources[name]=body;documents[kind]=parse(body)
 material,receipt=prepare_material(documents['material']);typed=verify_prepared_material(material,documents['material'],receipt)
 if documents['material']['provenance']['role']!=d['provenance']['role']:raise ValueError('Material and project scientific roles differ')
 initial=documents['initial'];keys(initial,('schema','mode','pond_cm','canopy_cm'))
 if initial!={'schema':'macro-v5-initial/1','mode':'material-hydrostatic-equilibrium','pond_cm':0.0,'canopy_cm':0.0}or any(not finite(initial[k])for k in('pond_cm','canopy_cm')):raise ValueError('Unsupported explicit initial state')
 boundary=documents['boundary']
 if boundary!={'schema':'macro-v5-boundary/1','bottom_mode':2,'swkimpl':0,'swkmean':1,'swsophy':0,'matrix_drainage_levels':1,'root_extraction':'disabled'}or any(type(boundary[k])is not int for k in boundary if k not in('schema','root_extraction')):raise ValueError('Unsupported explicit physical boundary')
 forcing=documents['forcing'];keys(forcing,('schema','intervals'));intervals=forcing['intervals'];n=len(typed.dz_cm)
 if forcing['schema']!='macro-v5-forcing/1'or not isinstance(intervals,list)or not intervals or len(intervals)*n>20000:raise ValueError('Bounded complete interval forcing required')
 values=[];previous=0.0
 for row in intervals:
  keys(row,FIELDS)
  if any(not finite(row[k])for k in FIELDS[:5])or row['t0_day']!=previous or row['t1_day']<=previous or row['net_rain_cm_day']<0:raise ValueError('Finite contiguous original forcing intervals required')
  values.extend(row[k]for k in FIELDS[:5]);previous=row['t1_day']
  for k in FIELDS[5:]:
   vector=row[k]
   if not isinstance(vector,list)or len(vector)!=n or any(not finite(x)or x<0 for x in vector):raise ValueError('Explicit nonnegative cell forcing required: '+k)
   if k=='root_extraction_cm_day'and any(x!=0 for x in vector):raise ValueError('Active root uptake requires its separately owned crop/root configuration; this profile explicitly disables it')
   values.extend(vector)
 packet=struct.pack('<9q2d',50802,typed.parameter_id,n,len(intervals),d['tile_id'],2,0,1,0,initial['pond_cm'],initial['canopy_cm'])+struct.pack('<'+str(len(values))+'d',*values)
 packet+=struct.pack('<I',zlib.crc32(packet))
 if len(packet)>1048576:raise ValueError('Forcing exceeds existing packet integrity bound')
 return dict(document=d,documents=documents,sources=sources,material=material,material_receipt=receipt,typed=typed,controls=packet,intervals=intervals)


def make_bundle(project,output,opt,reuse=None):
 data=load_project(project);output=new_output(output,Path(project).parent)
 from macro_project08_build import build
 output.mkdir();source=output/'source';source.mkdir()
 for name,body in data['sources'].items():
  target=source/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
 (output/'material.bin').write_bytes(data['material']);(output/'project.bin').write_bytes(data['controls'])
 b=build(output/'native-build',opt,reuse)
 r=dict(schema=SCHEMA,material=data['material_receipt'],provenance=data['document']['provenance'],source_files={n:H(v)for n,v in data['sources'].items()},packets={n:H((output/n).read_bytes())for n in('material.bin','project.bin')},build=b,host_sources={n:H((ROOT/n).read_bytes())for n in HOST},source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),native_limit_seconds=20,field_qualified=False)
 r['binding']=binding(r);atomic_json(output/'APPLICATION.json',r);return r


def binding(r):
 return H(json.dumps({k:r[k]for k in('schema','material','provenance','source_files','packets','host_sources')}|{'executable':r['build']['executable_sha256']},sort_keys=True,allow_nan=False).encode())


def verify_bundle(bundle):
 bundle=Path(bundle).resolve();r=parse((bundle/'APPLICATION.json').read_bytes());data=load_project(bundle/'source/project.json');b=r['build']
 if r['schema']!=SCHEMA or r['native_limit_seconds']!=20 or not b['build_complete']or r['binding']!=binding(r):raise ValueError('Invalid application binding')
 if {n:H(v)for n,v in data['sources'].items()}!=r['source_files']or data['material_receipt']!=r['material']or data['document']['provenance']!=r['provenance']:raise ValueError('Bound source documents changed')
 for name,body in(('material.bin',data['material']),('project.bin',data['controls'])):
  if (bundle/name).read_bytes()!=body or H(body)!=r['packets'][name]:raise ValueError('Source-to-packet mapping changed')
 exe=bundle/'native-build'/Path(b['executable']).name
 if H(exe.read_bytes())!=b['executable_sha256']:raise ValueError('Changed native executable')
 for row in b['compile']:
  if H((ROOT/row['source']).read_bytes())!=row['source_sha256']:raise ValueError('Changed compiled source '+row['source'])
 if {n:H((ROOT/n).read_bytes())for n in HOST}!=r['host_sources']:raise ValueError('Changed application host source')
 return r,data,exe


def write_checkpoint(path,native,record):
 raw=native.read_bytes();pending=path.with_name(path.name+'.pending')
 with zipfile.ZipFile(pending,'x',compression=zipfile.ZIP_DEFLATED)as z:
  z.writestr('native.bin',raw);z.writestr('record.json',json.dumps(record|{'native_sha256':H(raw)},sort_keys=True,allow_nan=False)+'\n')
 with pending.open('r+b')as f:f.flush();os.fsync(f.fileno())
 os.replace(pending,path)


def validate_history(record,data,payload):
 rows=record['rows'];index=record['interval'];state=read_inventory(payload,data['typed'])
 if type(index)is not int or not 0<index<=len(data['intervals'])or len(rows)!=index or state['clock']!=data['intervals'][index-1]['t1_day']or H(payload)!=record['native_sha256']:raise ValueError('Restart physical/output clock or hash differs')
 previous=None;total_in=0.0;total_out=0.0
 for i,row in enumerate(rows):
  f=data['intervals'][i]
  if row['interval']!=i+1 or row['t0_day']!=f['t0_day']or row['t1_day']!=f['t1_day']or len(row['stocks_start_cm'])!=4 or len(row['stocks_end_cm'])!=4 or any(not finite(x)for x in[*row['stocks_start_cm'],*row['stocks_end_cm'],row['in_cm'],row['out_cm']]):raise ValueError('Invalid accepted source clock or inventory')
  check_components(row['components_cm'],row['stocks_start_cm'],row['stocks_end_cm'],row['maximum_child_component_residual_cm'])
  if previous is not None and row['stocks_start_cm']!=previous:raise ValueError('Interrupted stock history')
  if i==0 and math.fsum(row['stocks_start_cm'])!=record['origin_stock_cm']:raise ValueError('Wrong original stock')
  total_in+=row['in_cm'];total_out+=row['out_cm'];previous=row['stocks_end_cm']
  cumulative=math.fsum([math.fsum(previous),-record['origin_stock_cm'],-total_in,total_out])
  interval=math.fsum([math.fsum(previous),-math.fsum(row['stocks_start_cm']),-row['in_cm'],row['out_cm']])
  if abs(cumulative)>1e-9 or abs(interval)>1e-9 or not finite(row['cumulative_residual_cm'])or row['cumulative_residual_cm']!=cumulative:raise ValueError('Interval/cumulative water or displayed history differs')
 if previous!=state['stocks_cm']or rows[-1]['native_sha256']!=state['sha256']or total_in!=record['total_in_cm']or total_out!=record['total_out_cm']:raise ValueError('Native and cumulative history differ')


def run_project(bundle,output,last=None,restart=None):
 bundle=Path(bundle).resolve();meta,data,exe=verify_bundle(bundle);output=new_output(output,bundle,*([restart]if restart else[]));last=len(data['intervals'])if last is None else last
 if type(last)is not int or not 1<=last<=len(data['intervals']):raise ValueError('Requested interval endpoint outside source')
 record=dict(binding=meta['binding'],interval=0,origin_stock_cm=None,total_in_cm=0.0,total_out_cm=0.0,rows=[]);payload=None
 if restart:
  with zipfile.ZipFile(restart)as z:
   if set(z.namelist())!={'native.bin','record.json'}:raise ValueError('Incomplete own restart capsule')
   payload=z.read('native.bin');record=parse(z.read('record.json'))
  if record['binding']!=meta['binding']:raise ValueError('Restart belongs to another complete source/build binding')
  validate_history(record,data,payload)
  if record['interval']>=last:raise ValueError('Restart endpoint is not before requested endpoint')
 output.mkdir();native=None;result=dict(status='RUNNING',binding=meta['binding'],accepted_interval=record['interval'],requested_interval=last,native_limit_seconds=20,routes=[])
 if payload is not None:native=output/'imported-native.bin';native.write_bytes(payload)
 def persist():atomic_json(output/'RESULT.json',result)
 def publish_history():
  atomic_json(output/'accepted-history.json',json.loads(json.dumps(record,sort_keys=True,allow_nan=False)))
  with(output/'intervals.csv').open('w',newline='')as f:
   writer=csv.writer(f);writer.writerow(('interval','t0_day','t1_day','stock_start_cm','stock_end_cm','in_cm','out_cm','cumulative_residual_cm'))
   for row in record['rows']:writer.writerow((row['interval'],row['t0_day'],row['t1_day'],math.fsum(row['stocks_start_cm']),math.fsum(row['stocks_end_cm']),row['in_cm'],row['out_cm'],row['cumulative_residual_cm']))
 publish_history();persist()
 if native is not None:write_checkpoint(output/'latest-accepted.zip',native,record)
 for index in range(record['interval']+1,last+1):
  step=output/('interval-'+str(index).zfill(4));step.mkdir();prefix=step/'native';argv=[str(exe),str(bundle),str(meta['material']['material_id']),str(index),str(prefix),str(native)if native else'-'];start=time.monotonic()
  try:
   q=subprocess.run(argv,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')});route=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
  except subprocess.TimeoutExpired as e:route=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
  route.update(argv=argv,seconds=time.monotonic()-start,limit_seconds=20);result['routes'].append(route);(step/'stdout').write_text(route['stdout']);(step/'stderr').write_text(route['stderr']);persist()
  if route['returncode']!=0 or route['censored']or route['seconds']>20:result['status']='NATIVE_REFUSED_OR_CENSORED';persist();return result
  initial=read_inventory((step/'native-initial.bin').read_bytes(),data['typed']);final=read_inventory((step/'native-final.bin').read_bytes(),data['typed']);forcing=data['intervals'][index-1]
  if initial['clock']!=forcing['t0_day']or final['clock']!=forcing['t1_day']or native is not None and (step/'native-initial.bin').read_bytes()!=native.read_bytes():raise ValueError('Physical source clock or complete continuation differs')
  lines=[line for line in route['stdout'].splitlines()if line.split()and line.split()[0]=='PROJECT_INTERVAL']
  if len(lines)!=1:raise ValueError('Missing accepted component/total receipt')
  values=list(map(float,lines[0].split()[1:]));assert len(values)==19
  if values[:2]!=[forcing['t0_day'],forcing['t1_day']]or any(abs(a-b)>1e-12 for a,b in zip(values[2:6],initial['stocks_cm'][:2]+final['stocks_cm'][:2])):raise ValueError('Printed and independent native stocks differ')
  check_components(values[8:18],initial['stocks_cm'],final['stocks_cm'],values[18])
  if abs(math.fsum([final['stock_cm'],-initial['stock_cm'],-values[6],values[7]]))>1e-9:raise ValueError('Independent interval water imbalance')
  if record['origin_stock_cm']is None:record['origin_stock_cm']=initial['stock_cm']
  record['total_in_cm']+=values[6];record['total_out_cm']+=values[7];residual=math.fsum([final['stock_cm'],-record['origin_stock_cm'],-record['total_in_cm'],record['total_out_cm']])
  if abs(residual)>1e-9:raise ValueError('Independent original-initial cumulative imbalance')
  row=dict(interval=index,t0_day=forcing['t0_day'],t1_day=forcing['t1_day'],stocks_start_cm=initial['stocks_cm'],stocks_end_cm=final['stocks_cm'],in_cm=values[6],out_cm=values[7],components_cm=values[8:18],maximum_child_component_residual_cm=values[18],cumulative_residual_cm=residual,native_sha256=final['sha256']);record['rows'].append(row);record['interval']=index;native=step/'native-final.bin';record['native_sha256']=final['sha256'];validate_history(record,data,native.read_bytes());write_checkpoint(output/'latest-accepted.zip',native,record);write_checkpoint(output/('accepted-interval-'+str(index)+'.zip'),native,record);publish_history();result['accepted_interval']=index;persist()
 result['status']='REQUESTED_INTERVALS_COMPLETED';persist();return result


def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--macro-v5-project',action='store_true',required=True);p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-only',action='store_true');p.add_argument('--build-bundle',type=Path);p.add_argument('--kernel-opt',choices=('O0','O2'),default='O2');p.add_argument('--reuse-record',type=Path);p.add_argument('--intervals',type=int);p.add_argument('--restart',type=Path);a=p.parse_args(argv)
 if a.build_only:
  if a.input is None or any(x is not None for x in(a.build_bundle,a.intervals,a.restart)):p.error('Build requires only source input, output and compiler selection')
  r=make_bundle(a.input,a.output,a.kernel_opt,a.reuse_record);print(json.dumps(dict(status='BUILD_COMPLETE',binding=r['binding'])));return 0
 if a.build_bundle is None or a.input is not None or a.reuse_record is not None:p.error('Execution requires only a verified build bundle and selected endpoint/restart')
 existed=a.output.exists()
 try:r=run_project(a.build_bundle,a.output,a.intervals,a.restart)
 except Exception as error:
  path=a.output/'RESULT.json'
  if not existed and path.is_file():
   result=parse(path.read_bytes());result.update(status='PUBLIC_PROJECT_REFUSED',failure_type=type(error).__name__,failure_message=str(error));atomic_json(path,result)
  raise
 return 0 if r['status']=='REQUESTED_INTERVALS_COMPLETED'else 1
