"""Independent original-HTTP/native121 byte reader; no compilers or models."""
import argparse,io,json,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science121.forward_gate import inspect as clock_read
from tests.nomacro_science121.inspect_state import read_profile
from tests.nomacro_science121.inspect_internal import inspect as internal_read

def same(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)
def relative(path):
 path=path.replace('\\','/');assert path.count('/science121/')==1
 value=path.split('/science121/',1)[1];assert value and '..' not in value.split('/')
 return value

class ImagePath(LogicalPath):
 def __truediv__(self,name):return ImagePath(self.reader,(self.path+'/'+str(name)).strip('/'))
 def exists(self):
  try:self.read_bytes();return True
  except (KeyError,FileNotFoundError):return False

def inspect(read,head,host,output=None):
 q=json.loads(read('NATIVE121.json'));assert q['actual_source']==head and q['host']==host and q['status']=='NATIVE121_ACTUAL_FORWARD_CLOCK_WHOLE_STATE_COLD_AND_ORIGINAL_B1_INTERNAL_RETRY_FULL_ENERGY_PASS'
 assert q['component_thermal_prefixes']==24 and q['actual_original_workers']==4 and q['accepted_changed_suffix_days']==2 and q['new_optional_owner_compiles']==4 and q['neutral_component_caller_compiles']==q['observer_bridge_compiles']==4 and q['links']==8
 assert q['old_physics_compiles']==q['original_full_periods_reexecuted']==q['excluded_pair_actual_selections']==0 and not q['whole_SWAP_energy_qualified'] and not q['joint121_original_application_owner_selected'] and not q['all_legacy_private_heap_qualified']
 prepared=q['reused_core'];assert len(prepared['materialized'])==44;ars={};zips={};images={}
 def archive(pin):
  key=(pin['data'],pin.get('path',pin.get('manifest_path')))
  if key not in ars:ars[key]=Archive(pin) if 'manifest_path' in pin else RetainedArchive(pin)
  return ars[key]
 def zip_image(pin,logical):
  key=(pin['data'],logical)
  if key not in zips:
   body=archive(pin).read(logical);zips[key]=zipfile.ZipFile(io.BytesIO(body));assert zips[key].testzip() is None
  return zips[key]
 for name,row in prepared['materialized'].items():
  body=zip_image(row['pin'],row['archive_logical']).read(row['member']);assert len(body)==row['bytes'] and H(body)==row['sha256'];images[name]=body
  path='src/'+('solver/' if Path(name).stem=='mod_reference_linear_solver' else 'process/')+Path(name).stem+'.f90';assert git('show',head+':'+path)==git('show','HEAD:'+path)
 profiles={}
 for opt in ['O0','O2']:
  forward='work/science121-forward-'+opt+'-v1/';raw='work/science121-forward-clock-raw-v1/'+opt+'/';c=json.loads(read(raw+'EXECUTION121.json'));assert same(c,q['clock_reports'][opt]) and c['actual_source']==head and same(c['compiler'],prepared['compiler'])
  flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];assert c['flags']==flags
  clock=clock_read(lambda n:read(raw+n));assert same(clock,json.loads(read(raw+'INDEPENDENT121.json')))
  for path,sha in c['actual_source_sha256'].items():assert H(git('show',head+':'+path))==sha
  for name,sha in c['actual_owner_product_sha256'].items():assert H(read(forward+name))==sha
  for path,sha in c['actual_link_input_sha256'].items():
   name=path.replace('\\','/').split('/')[-1];body=read(forward+name) if name in ['mod_soil_tissue_clock121.o','mod_joint_soil_tissue_state121.o','forward121.o'] else images[opt+'/'+name];assert H(body)==sha
  assert read(forward+'forward121.f90')==git('show',head+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',head+':tests/nomacro_science121/forward_driver.f90')
  assert H(read(forward+('forward121.exe' if host=='Windows' else 'forward121')))==c['binary_sha256']
  for event in c['events'][:4]:assert event['argv'][1:1+len(flags)]==flags
  state='work/science121-nondyadic-state-raw-v1/'+opt;s=json.loads(read(state+'/EXECUTION121.json'));assert same(s,q['state_reports'][opt]) and s['actual_source']==head and same(s['compiler'],prepared['compiler'])
  assert s['actual_state_caller_processes']==31 and s['neutral_state_caller_compiles']==s['links']==1 and s['old_physics_compiles']==s['new_joint_owner_compiles']==s['original_periods_reexecuted']==s['actual_original_application_models']==0 and len(s['events'])==33 and s['flags']==flags
  for event in s['events']:
   assert event['status']=='TERMINAL' and event['returncode']==0 and event['pid']>0 and not event.get('timed_out')
   for stream in ['stdout','stderr']:assert H(read(relative(event[stream+'_path'])))==event[stream+'_sha256']
  for path,sha in s['source_sha256'].items():assert H(git('show',head+':'+path))==sha
  root='work/science121-state-'+opt+'-v1/';assert read(root+'caller121.f90')==git('show',head+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',head+':tests/nomacro_science121/state_driver.f90')
  for path,sha in s['actual_link_input_sha256'].items():
   name=path.replace('\\','/').split('/')[-1];body=read(root+name) if name=='caller121.o' else read(forward+name) if name in ['mod_soil_tissue_clock121.o','mod_joint_soil_tissue_state121.o'] else images[opt+'/'+name];assert H(body)==sha
  assert H(read(root+('state121.exe' if host=='Windows' else 'state121')))==s['binary_sha256'];physical=read_profile(read,state);assert same(physical,json.loads(read(state+'/INDEPENDENT121.json')))
  profiles[opt]=dict(clock=clock,state=physical)
 app=q['reused_original_application'];pin=app['retained'];old=zip_image(pin,'original-http/'+str(pin['original_artifact_id'])+'.zip')
 def original(logical):
  assert logical.startswith('local/');return old.read(logical.removeprefix('local/'))
 def actual_or_retained(name):
  # Cache input bodies are deliberately absent from the uploaded artifact.
  # Read them from their original retained member and verify the actual input
  # binding. This is input reuse, never a reconstructed model observation.
  prefix='work/science121-retained-energy112-cache-v1/'
  if name.startswith(prefix):
   key=name.removeprefix(prefix);row=app['materialized'][key];body=old.read(row['original_HTTP_member']);assert len(body)==row['bytes'] and H(body)==row['sha256'];return body
  return read(name)
 for opt in ['O0','O2']:
  for mode in ['retry','omitted']:
   root='work/science121-internal-'+mode+'-'+opt+'-v1/';build=json.loads(read(root+'OBSERVER_BUILD121.json'));assert build['actual_source']==head and build['actual_compiles']==build['actual_links']==1 and build['numerical_units_compiled']==build['legacy_units_compiled']==build['model_executions']==0 and build['last_returncode']==0
   assert build['compiler_sha256']==prepared['compiler']['sha256'] and build['omitted_private_restore']==(mode=='omitted')
   original_bridge=old.read(opt+'/build/selected/energy26_temperature.f90');assert H(original_bridge)==build['original_bridge_sha256'];at=original_bridge.index(b"subroutine energy08_temperature(task)bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')");wrapper=git('show',head+':tests/nomacro_science121/internal_retry_wrapper.f90').replace(b'\r\n',b'\n');prefix=original_bridge[:at]
   if mode=='omitted':
    wrapper=wrapper.replace(b'OMIT121=.false.',b'OMIT121=.true.');anchor=b'  call put_b1_private105(private_before112,private_status112)';assert prefix.count(anchor)==1;prefix=prefix.replace(anchor,b'  private_status112=0 ! Explicit omitted-private-restore qualification control')
   assert read(root+'energy26_temperature.f90')==prefix+wrapper
   assert H(read(root+'internal-thermal121.exe'))==build['executable_sha256']
   for path,sha in build['dependencies'].items():
    parts=path.replace('\\','/').split('/');folder,name=parts[-2:]
    member=opt+'/build/selected/'+name if folder=='selected' else 'input-cache/'+opt+'/parent/'+name if folder=='parent' else 'input-cache/provider/'+folder+'/'+name
    assert H(old.read(member))==sha
 internal=internal_read(ImagePath(actual_or_retained,'work'),ImagePath(actual_or_retained,'work/science121-internal-application-raw-v1'),ImagePath(actual_or_retained,'work/science121-internal-negative-raw-v1'),output,original_read=original,material_binding=app,resolve_checkpoint=lambda path:ImagePath(actual_or_retained,relative(path)))
 expected=q['independent_application_read'];assert same(expected,json.loads(read('INDEPENDENT_INTERNAL121.json')))
 assert same({k:v for k,v in internal.items() if k!='actual_reader_source'},{k:v for k,v in expected.items() if k!='actual_reader_source'})
 return dict(status='INDEPENDENT_ORIGINAL_NATIVE121_CLOCK_STATE_COLD_ACTUAL_B1_INTERNAL_RETRY_NATIVE_AND_FULL_DECLARED_PREFIX_ENERGY_PASS',actual_native_source=head,host=host,profiles=profiles,application=internal,actual_Git_input_images_read=44,component_thermal_prefixes=24,application_thermal_prefixes=internal['thermal_prefixes'],compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,joint121_original_application_owner_selected=False,all_legacy_private_heap_qualified=False)

def run(http,output):
 assert not git('status','--porcelain') and not output.exists();custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY121.json').read_bytes());assert custody['actual_conclusion']=='success';result=dict(actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={})
 for row in custody['original_HTTPs']:
  body=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(body)==row['bytes'] and H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;index=json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes());assert set(index)=={n for n in z.namelist() if not n.endswith('/')}
  for name,item in index.items():value=z.read(name);assert len(value)==item['bytes'] and H(value)==item['sha256']
  host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in result['hosts'];result['hosts'][host]=inspect(z.read,custody['actual_source'],host,output.parent/('INDEPENDENT_ORIGINAL_'+host+'_INTERNAL121.json'));print('Read original121 '+host,flush=True)
 assert set(result['hosts'])=={'Windows','Ubuntu'};result.update(status='INDEPENDENT_FOUR_NATIVE121_CLOCK_STATE_AND_REAL_B1_INTERNAL_ROLLBACK_ENERGY_PROFILES_PASS',component_thermal_prefixes=48,application_thermal_prefixes=sum(p['application_thermal_prefixes'] for p in result['hosts'].values()),compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
