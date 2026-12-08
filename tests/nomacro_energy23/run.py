"""New Gash case association on exact retained E22 executables; zero compiles."""
import argparse,contextlib,copy,hashlib,io,json,os,re,shutil,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy22 import original_project as physical
from app.soil_energy08.protocol import frames
from tests.nomacro_energy22.native import observe
from tests.nomacro_energy23.source import check,BASE
SCI22='15243a18e8e653907068ecd36c6ac343b697fb23'
NATIVE={
 ('Windows','O0'):('16160206593','dab30bb2c367bb3131843265c9e8620bf2eec96041c9c7c6bf3f5dd6bd29dced'),
 ('Windows','O2'):('16160775667','1f46a4ad158f0c2ea24d6fcb4c1bedc8a20e68622485b02d110b197e43b09abe'),
 ('Ubuntu','O0'):('16159667322','16c284d2cf797dabeee789ac65ce74c6c7af51fee11cc100794d2c02f0997a9a'),
 ('Ubuntu','O2'):('16158808661','9fbc4a93c1fdd04af5d3543d79d18cf7d48496ca9f7162e7ae5c6cb6cfd3a5c0')}
HOSTS={'d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371':'Windows-local16','863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'Windows','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'Ubuntu'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def original(opt,pin):
 host=HOSTS[pin]
 if host=='Windows-local16':
  assert opt=='O2';data='d0087e6374da26da8e8372b8481ccb569fb1a0e0';path='integration/nomacro-energy22/RAW/ENERGY22_LOCAL_CHECKPOINT01.zip';digest='71530f99ded9b37fd9b291006dd5972c3eaac9c058addb177e3e7b4ee377ffa3';prefix='local/O2/v2/native/'
 else:data='b154ec055d51863fed87be504a56875e7f4f5e82';path='integration/nomacro-energy22/RAW/ENERGY22_RAW_V1.zip';digest='818c91025a91724ae472ca1c633f6ba11c317429c41664ab97b83ed1f69231b0';prefix='native/'
 raw=git('cat-file','blob',data+':'+path);assert H(raw)==digest;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;provenance=dict(data=data,path=path,sha256=digest,host=host,original_HTTP=None)
 if host!='Windows-local16':
  aid,sha=NATIVE[host,opt];body=z.read('audit/'+aid+'.zip');assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;provenance['original_HTTP']=dict(artifact_id=aid,sha256=sha)
 return z,prefix,provenance
def validate_sources(meta):
 # One real Git batch, preserving every exact source/compiled-byte check.
 pins={}
 for path,pin in [*meta['sources'].items(),*meta['runtime_sources'].items(),*meta['parent_BUILD']['identity']['kernel_sources']]:pins.setdefault(path,set()).add(pin)
 requests=[ref+':'+path for path in pins for ref in (SCI22,BASE)]
 response=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(requests)+'\n').encode(),cwd=ROOT,capture_output=True,check=True).stdout;offset=0;bodies={}
 for name in requests:
  end=response.index(b'\n',offset);header=response[offset:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);offset=end+1;body=response[offset:offset+size];offset+=size;assert response[offset:offset+1]==b'\n';offset+=1;bodies[name]=body
 assert offset==len(response)
 for path,compiled_pins in pins.items():
  body=bodies[SCI22+':'+path];assert compiled_pins<={H(body),H(body.replace(b'\n',b'\r\n'))},path
  assert bodies[BASE+':'+path]==body,path
  assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==body.replace(b'\r\n',b'\n'),path
 return dict(source_paths=len(pins),real_Git_batch_calls=1,exact_compiled_source_pins_checked=True,original_producer_identity_preserved=True)
def prepare(output,opt,consumer):
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());z,prefix,provenance=original(opt,pin);build_bytes=z.read(prefix+'energy/BUILD.json');meta=json.loads(build_bytes);assert meta['compiler_sha256']==pin and meta['optimization']==opt
 assert meta['actual_source']==('f6ce62d60bb37d234d597680d8745d212d7eb933' if HOSTS[pin]=='Windows-local16' else SCI22)
 source_validation=validate_sources(meta)
 bundle=output/'producer';bundle.mkdir();(bundle/'BUILD.json').write_bytes(build_bytes);members={}
 for name,key in [('energy22-donor','donor_sha256'),('day_kernel','kernel_sha256')]:
  filename=name+('.exe' if os.name=='nt' else '');body=z.read(prefix+'energy/'+filename);assert H(body)==meta[key];p=bundle/filename;p.write_bytes(body)
  if os.name!='nt':p.chmod(p.stat().st_mode|0o111)
  members[filename]=H(body)
 name='restart_publish.dll' if os.name=='nt' else 'restart_publish.so';body=z.read(prefix+'energy/'+name);assert H(body)==meta['parent_BUILD']['identity']['restart_publisher']['library_sha256'];(bundle/name).write_bytes(body);members[name]=H(body)
 physical.host.validate_restart_publisher(bundle,meta['parent_BUILD']['identity']['restart_publisher'])
 case=output/'case';case.mkdir();before={}
 for name in z.namelist():
  if name.startswith(prefix+'case/') and not name.endswith('/'):
   relative=name.removeprefix(prefix+'case/');assert '/' not in relative;body=z.read(name);(case/relative).write_bytes(body);before[relative]=H(body)
 original_binding_bytes=z.read(prefix+'full/BINDING.json');binding=json.loads(original_binding_bytes);assert binding['inputs']==before and binding['energy_model']['build_sha256']==H(build_bytes)
 maize=(case/'maize.crp').read_bytes();changed,n=re.subn(rb'(?mi)^([ \t]*SWINTER[ \t]*=[ \t]*)1(?=[ \t!\r\n])',rb'\g<1>2',maize);assert n==1 and changed.replace(b'SWINTER = 2',b'SWINTER = 1')==maize
 (case/'maize.crp').write_bytes(changed);after={p.name:H(p.read_bytes()) for p in case.iterdir()};assert {name for name in before if before[name]!=after[name]}=={'maize.crp'}
 forcing=output/'energy22.dat';forcing.write_bytes(z.read(prefix+'energy22.dat'));physical.preflight(case,forcing);assert H(forcing.read_bytes())==binding['energy_model']['forcing_sha256']
 project=physical.inputs.load(case,time_step_policy=meta['parent_BUILD']['identity']['time_step_policy'],original_output=True)
 association=dict(schema='SWAP5_ENERGY23_RUNTIME_GASH_CASE_ASSOCIATION_V1',consumer_source=consumer,physical_model=physical.MODEL,actual_compiled_producer=meta['actual_source'],original_producer_case=binding['case'],new_runtime_case=project.case,original_producer_BUILD_sha256=H(build_bytes),original_producer_binding_sha256=H(original_binding_bytes),original_archive=provenance,original_compiled_runtime_bytes=members,original_inputs=before,new_runtime_inputs=after,only_input_change='Exact single SWINTER1 to2 byte substitution; original Gash table and all other controlled source bytes literal',original_Gash_table_literal=True,original_water_reference_parent_is_producer_record_not_recompiled=True,compiler_executions=0,production_source_compiles=0,original_legacy_compiles=0,excluded_pair_actual_selections=0)
 association['physical_source_validation']=source_validation
 new=copy.deepcopy(binding);new['case']=project.case;new['inputs']=after;new['case_association']=association
 (output/'PRODUCER_BINDING.json').write_bytes(original_binding_bytes);(output/'GASH_ASSOCIATION.json').write_text(json.dumps(association,indent=2)+'\n');(output/'GASH_BINDING.json').write_text(json.dumps(new,indent=2)+'\n');(output/'original-Braden-day1.zip').write_bytes(z.read(prefix+'full/accepted-column-1-day-1.zip'))
 return new,project,association
def run_model(output,bundle,case,forcing,binding,project,*,restart=None,restart_day=0):
 output.mkdir(exist_ok=False);receipt=None;origin=None
 if restart:origin=output/'origin';receipt=physical.host.verify_checkpoint(restart,restart_day,binding,origin)
 env={'SWAP5_ENERGY08':'1','SWAP5_ENERGY22':'1','SWAP5_ENERGY17':'0','SWAP5_ENERGY16':'0','SWAP5_ENERGY08_CONFIG':str(forcing)};saved={k:os.environ.get(k) for k in env};os.environ.update(env);(output/'BINDING.json').write_text(json.dumps(binding,indent=2)+'\n');start=time.monotonic()
 try:
  with contextlib.ExitStack() as stack:
   runner=physical.host.DailyHost(stack,physical.host.executable(bundle,'energy22-donor'),physical.host.executable(bundle,'day_kernel'),case,output,[physical.host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=binding,model=project.model,project=project)
   with (output/'daily.jsonl').open('w') as journal:
    for day in range(restart_day+1,4):
     row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush();assert row['committed'] and time.monotonic()-start<180
   runner.close()
 finally:
  for k,v in saved.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
def finish(output,binding,association):
 observations={kind:observe(output/kind/'original') for kind in ('full','cold')}
 for kind in ('full','cold'):
  lines=iter((output/kind/'original/energy22-original-input.txt').read_text().splitlines())
  for line in lines:
   h=line.split();next(lines);next(lines);next(lines)
   if h[-1]=='T':assert int(h[5])==2
  assert observations[kind]['actual_wet_frames']>0
 def endpoint(kind):
  with zipfile.ZipFile(output/kind/'accepted-column-1-day-3.zip') as z:return {n:z.read(n) for n in ('result.end','macro.bin')}
 assert endpoint('full')==endpoint('cold')
 full=list(frames(output/'full/original/energy08-trace.txt'));cold=list(frames(output/'cold/original/energy08-trace.txt'));cut=full[0][0]+1;assert [r for r in full if r[0]>=cut-1e-8]==cold and cold
 def surface(path):
  rows=iter(path.read_text().splitlines())
  for line in rows:
   h=line.split();yield (list(map(float,h[1:3])),int(h[3]),list(map(float,next(rows).split())),list(map(float,next(rows).split())),list(map(float,next(rows).split())))
 assert [r for r in surface(output/'full/original/energy22-surface.txt') if r[0][0]>=cut-1e-8]==list(surface(output/'cold/original/energy22-surface.txt'))
 def refuses(checkpoint,wrong,target):
  try:physical.host.verify_checkpoint(checkpoint,1,wrong,output/target)
  except ValueError as ex:return str(ex)
  raise AssertionError('Foreign case checkpoint accepted')
 old=json.loads((output/'PRODUCER_BINDING.json').read_bytes());wrong_old=refuses(output/'full/accepted-column-1-day-1.zip',old,'wrong-Braden-binding');wrong_new=refuses(output/'original-Braden-day1.zip',binding,'wrong-Gash-binding')
 for filename,pin in association['original_compiled_runtime_bytes'].items():assert H((output/'producer'/filename).read_bytes())==pin
 return dict(observations=observations,original_Gash_table_literal=True,actual_original_emerged_SW_INTER=2,complete_original_native_endpoint_bytes_exact=True,exact_energy_surface_root_leaf_cold_suffix=True,foreign_Braden_Gash_case_associations_refused=[wrong_old,wrong_new],actual_physical_binary_producer=association['actual_compiled_producer'],exact_compiled_runtime_bytes=association['original_compiled_runtime_bytes'],compiler_executions=0,production_source_compiles=0,original_legacy_compiles=0,old_Braden_model_periods_repeated=0,unique_new_primary_Gash_days=3,new_Gash_cold_continuation_days=2,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_Gash_admitted=False,excluded_pair_actual_selections=0)
def run(output,opt,binding_only=False):
 output.mkdir(exist_ok=False);start=time.monotonic();scope=check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');native=output/'native';binding,project,association=prepare(native,opt,scope['actual_head'])
 if binding_only:
  result=dict(status='ACTUAL_RETAINED_BINARY_NEW_GASH_BINDING_READ_ONLY_PASS',actual_source=scope['actual_head'],association=association,model_executions=0,compiler_executions=0)
 else:
  run_model(native/'full',native/'producer',native/'case',native/'energy22.dat',binding,project);run_model(native/'cold',native/'producer',native/'case',native/'energy22.dat',binding,project,restart=native/'full/accepted-column-1-day-1.zip',restart_day=1);result=dict(status='ACTUAL_RETAINED_E22_BINARY_ORIGINAL_GASH_COMPLETE_ENERGY_AND_COLD_PASS',actual_source=scope['actual_head'],optimization=opt,compiler_sha256=H(Path(shutil.which('gfortran')).read_bytes()),association=association,**finish(native,binding,association),wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('association','observations')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--binding-only',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.binding_only)
