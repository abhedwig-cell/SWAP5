"""Recover matching current local108 literal objects and original E26 inputs."""
import argparse,io,json,os,pathlib,shutil,sys,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H,blobs,git
from tests.nomacro_science108.inputs import prepare as original_inputs
from tests.nomacro_science111.original import original as original26
from app.soil_energy26.original_project import preflight
LOCAL_COMPILER='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'

def prepare(out,provider):
 assert out.is_dir() and not any(out.iterdir()) and (provider/'swap-obj').is_dir()
 compiler=pathlib.Path(shutil.which('gfortran'));actual_compiler=H(compiler.read_bytes());assert actual_compiler==LOCAL_COMPILER,'This recovery selects only the actual matching local108 compiler'
 pin=json.loads((R/'integration/nomacro-science108/CURRENT_CUSTODY_V1.json').read_bytes())['local108'];archives={}
 def archive(p):
  key=(p['data'],p['path'],p['sha256'])
  if key not in archives:archives[key]=RetainedArchive(p)
  return archives[key]
 def read(p,name):
  a=archive(p)
  if name in a.manifest['files']:return a.read(name),[dict(custody=p,logical=name,locator=a.manifest['files'][name])]
  row=a.manifest['external_actual_unchanged_member_locators'][name];body,chain=read(row['retained'],row['logical']);return body,[dict(custody=p,logical=name,external_locator=row),*chain]
 a=archive(pin);inputs=original_inputs(out/'producer-inputs',pin);record=dict(status='BEFORE_CURRENT_MATCHING_LOCAL108_OBJECT_AND_ORIGINAL_E26_INPUT_RECOVERY',actual_recovery_source=git('rev-parse','HEAD').decode().strip(),compiler_sha256=actual_compiler,original_current108_custody=pin,original_input_identity=inputs,routes={},calendars={},compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 names=sorted(set(a.manifest['files'])|set(a.manifest['external_actual_unchanged_member_locators']))
 for opt in ['O0','O2']:
  root=out/opt;root.mkdir();files={}
  for kind,prefix in [('parent','local-'+opt+'/build/parent-build/parent/'),('literal24','local-'+opt+'/build/literal/')]:
   target=root/kind;target.mkdir()
   for logical in names:
    if not logical.startswith(prefix):continue
    name=pathlib.PurePosixPath(logical[len(prefix):]);assert len(name.parts)==1 and '..' not in name.parts
    if name.name!='BUILD.json' and name.suffix not in ['.f90','.o','.mod','.dll','.so','.exe'] and name.name not in ['day_kernel','energy24-donor']:continue
    body,chain=read(pin,logical);p=target/name.name;p.write_bytes(body);assert H(p.read_bytes())==H(body);files[kind+'/'+name.name]=dict(bytes=len(body),sha256=H(body),original_locator_chain=chain)
  prior=json.loads((root/'literal24/BUILD.json').read_bytes());parent_body=(root/'parent/BUILD.json').read_bytes();parent=json.loads(parent_body)
  assert prior['compiler_sha256']==parent['identity']['compiler_sha256']==actual_compiler and prior['optimization']==opt
  assert prior['model']=='original-daily-simple-crop-finite-rutter-water-energy24-v1' and prior['numerical_policy']=='ENERGY17_WATER_CLOSURE_V1' and prior['legacy_B1_sources_changed'] is False
  assert prior['parent_BUILD']==parent and prior['parent_BUILD_sha256']==H(parent_body)
  expected={**prior['sources'],**prior['runtime_sources']};old=blobs(prior['actual_source'],sorted(expected));current=blobs('HEAD',sorted(expected))
  for path,sha in expected.items():
   lf=old[path].replace(b'\r\n',b'\n');assert sha in [H(old[path]),H(lf),H(lf.replace(b'\n',b'\r\n'))] and current[path].replace(b'\r\n',b'\n')==lf,('Changed current literal24 source',path)
  assert {p:H((out/'producer-inputs/case'/p).read_bytes()) for p in parent['binding']['inputs']}==parent['binding']['inputs']
  for name,sha in parent['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==sha,('Provider changed',name)
  assert H((provider/'swap-obj/temperature.o').read_bytes())==prior['original_temperature_object_sha256']
  for name,key in [('day_kernel.exe' if os.name=='nt' else 'day_kernel','kernel_sha256'),('energy24-donor.exe' if os.name=='nt' else 'energy24-donor','donor_sha256')]:assert H((root/'literal24'/name).read_bytes())==prior[key]
  record['routes'][opt]=dict(actual_original_build_source=prior['actual_source'],compiler_sha256=actual_compiler,optimization=opt,numerical_policy=prior['numerical_policy'],actual_source_bindings_checked=len(expected),current_source_bodies_equal_after_explicit_LF_decode=True,original_parent_BUILD_sha256=H(parent_body),original_literal24_BUILD_sha256=H((root/'literal24/BUILD.json').read_bytes()),files=files)
 z,index=original26();manifest=json.loads(z.read('MANIFEST.json'));aid='16194501302';http=z.read('audit/'+aid+'.zip');row=manifest['files']['audit/'+aid+'.zip'];assert len(http)==row['bytes'] and H(http)==row['sha256'];native=zipfile.ZipFile(io.BytesIO(http));assert native.testzip() is None
 for calendar in ['application','later-harvest']:
  target=out/calendar;target.mkdir();rows={}
  for name in native.namelist():
   if name.endswith('/') or not (name.startswith(calendar+'/case/') or name==calendar+'/energy26.dat'):continue
   relative=pathlib.PurePosixPath(name).relative_to(calendar);assert not relative.is_absolute() and '..' not in relative.parts;p=target.joinpath(*relative.parts);p.parent.mkdir(parents=True,exist_ok=True);body=native.read(name);p.write_bytes(body);rows[relative.as_posix()]=dict(bytes=len(body),sha256=H(body),original_E26_HTTP_artifact=aid,original_E26_HTTP_sha256=H(http),original_HTTP_member=name,role='Original manufactured input bytes only; old native compiler/binary identity not transferred to local16.2')
  switches=preflight(target/'case',target/'energy26.dat');assert switches['SWMACRO']==0 and switches['SWBOTB']==6 and switches.get('SWTILL',0)==0
  record['calendars'][calendar]=dict(original_scientific_source=manifest['actual_scientific_source'],files=rows,selectors=switches,original_parameters_and_manufactured_roles_unchanged=True)
 record['status']='MATCHING_CURRENT_LOCAL108_LITERAL_OBJECTS_AND_EXACT_ORIGINAL_E26_INPUTS_RECOVERED_NO_COMPILE_OR_MODEL';(out/'PREPARED112.json').write_text(json.dumps(record,indent=2)+'\n');return record

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--provider-build',type=pathlib.Path,required=True);a=p.parse_args();q=prepare(a.output.resolve(),a.provider_build.resolve());print(json.dumps({k:q[k] for k in ['status','compiler_sha256','compiler_executions','model_executions']}))
