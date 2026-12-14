"""Survey and recover exact native108 providers and original E26 case bytes."""
import io,json,os,pathlib,shutil,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H,blobs,git
from tests.nomacro_science111.original import original
from app.soil_energy26.original_project import preflight

HOSTS={'Ubuntu':('16689638676',{'O0':'16193362740','O2':'16192359869'}),'Windows':('16690730579',{'O0':'16194501302','O2':'16193976900'})}
R=pathlib.Path(__file__).resolve().parents[2]

def load(host):
 pin=json.loads((R/'integration/nomacro-science108/CURRENT_CUSTODY_V1.json').read_bytes())['native108'];index=RetainedArchive(pin);hostpin=index.manifest['original_host_capsules'][host];a=RetainedArchive(hostpin);aid,oldids=HOSTS[host];raw=a.read('original-http/'+aid+'.zip');assert H(raw)==hostpin['original_HTTP_sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 e,_=original();manifest=json.loads(e.read('MANIFEST.json'));old={};pins={}
 for opt,oid in oldids.items():
  logical='audit/'+oid+'.zip';raw=e.read(logical);row=manifest['files'][logical];assert len(raw)==row['bytes'] and H(raw)==row['sha256'];old[opt]=zipfile.ZipFile(io.BytesIO(raw));assert old[opt].testzip() is None;pins[opt]=dict(original_E26_artifact=oid,original_E26_HTTP_sha256=H(raw),original_E26_producer=manifest['actual_scientific_source'])
 return z,old,dict(native108_index=pin,native108_host=hostpin,original_E26=pins)

def survey(host):
 z,old,pins=load(host);q=dict(host=host,pins=pins,contexts={},compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 for opt,e in old.items():
  a=json.loads(z.read(opt+'/build/literal/BUILD.json'));b=json.loads(e.read('application/energy/BUILD.json'));assert a['compiler_sha256']==b['compiler_sha256'] and a['optimization']==b['optimization']==opt and a['numerical_policy']==b['numerical_policy']=='ENERGY17_WATER_CLOSURE_V1'
  parent=a['parent_BUILD'];prior=parent['identity'];orig=b['parent_BUILD']['identity'];expected={**a['sources'],**a['runtime_sources']};oldsource=blobs(a['actual_source'],sorted(expected));current=blobs('HEAD',sorted(expected))
  for path,sha in expected.items():
   body=oldsource[path];lf=body.replace(b'\r\n',b'\n');assert sha in [H(body),H(lf),H(lf.replace(b'\n',b'\r\n'))] and current[path].replace(b'\r\n',b'\n')==lf,('Changed current native108 dependency',host,opt,path)
  differences=[n for n in set(prior['donor_objects'])|set(orig['donor_objects']) if prior['donor_objects'].get(n)!=orig['donor_objects'].get(n)]
  for n,sha in prior['donor_objects'].items():assert H(z.read('provider-build/provider/build/swap-obj/'+n))==sha
  assert H(z.read('provider-build/provider/build/ttutil-obj/libttutil.a'))==prior['ttutil_library'] and H(z.read(opt+'/build/parent-build/parent/BUILD.json'))==a['parent_BUILD_sha256']
  assert a['sources']==b['previous_energy_BUILD']['sources']
  for n,sha in parent['binding']['inputs'].items():assert H(z.read('inputs/case/'+n))==sha
  for calendar in ['application','later-harvest']:
   def read(name):return e.read(calendar+'/case/'+name)
   switches=__import__('app.soil_energy08.original_project',fromlist=['inputs']).inputs.switches(read('swap.swp').decode('cp1252'));assert switches['SWMACRO']==0 and switches['SWBOTB']==6 and switches.get('SWTILL',0)==0
  caller=json.loads(z.read(opt+'/rollback/ROLLBACK108.json'));assert caller['compiler_sha256']==a['compiler_sha256'] and caller['optimization']==opt
  q['contexts'][opt]=dict(compiler_sha256=a['compiler_sha256'],compiler=prior['compiler'],optimization=opt,current_native108_build_source=a['actual_source'],source_dependencies_checked=len(expected),old_E26_provider_object_differences=differences,ttutil_library_equal=prior['ttutil_library']==orig['ttutil_library'],all_original_literal_periods_inheritable_without_current_execution=not differences and prior['ttutil_library']==orig['ttutil_library'],decision='Select affected current paired E26 full/cold/private routes; retain original E26 periods and books under original identity without rerun or relabelling',old_compiled_caller_sha256=H(z.read(opt+'/rollback/old.o')))
 q['status']='NATIVE112_ORIGINAL_PROVIDER_SOURCE_COMPILER_INPUT_AND_REUSE_SURVEY_PASS_NO_EXECUTION';return q

def prepare(out,host):
 assert out.is_dir() and not any(out.iterdir());q=survey(host);z,old,pins=load(host);fc=pathlib.Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes());assert all(c['compiler_sha256']==compiler for c in q['contexts'].values()),'Current native compiler differs from accepted provider ABI; no object reuse or model selection'
 record=dict(status='BEFORE_NATIVE112_RECOVERY',actual_recovery_source=git('rev-parse','HEAD').decode().strip(),compiler_sha256=compiler,routes={},calendars={},compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,native_survey=q,materialized={})
 def put(name,body,locator):
  p=out.joinpath(*pathlib.PurePosixPath(name).parts);assert not pathlib.PurePosixPath(name).is_absolute() and '..' not in pathlib.PurePosixPath(name).parts;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);record['materialized'][name]=dict(bytes=len(body),sha256=H(body),original_locator=locator)
 for name in z.namelist():
  if name.endswith('/'):continue
  relative=None
  if name.startswith('provider-build/provider/build/'):relative='provider/'+name.removeprefix('provider-build/provider/build/')
  elif name.startswith('inputs/case/'):relative='producer-inputs/'+name.removeprefix('inputs/')
  elif name=='inputs/energy24.dat':relative='producer-inputs/energy24.dat'
  for opt in ['O0','O2']:
   for kind,prefix in [('parent',opt+'/build/parent-build/parent/'),('literal24',opt+'/build/literal/')]:
    if name.startswith(prefix):relative=opt+'/'+kind+'/'+name.removeprefix(prefix)
   if name in [opt+'/rollback/old.o',opt+'/rollback/driver.f90',opt+'/rollback/ROLLBACK108.json']:relative='oldcallers/'+opt+'/'+name.rsplit('/',1)[1]
  if relative:put(relative,z.read(name),dict(native108_host=pins['native108_host'],member=name))
 for calendar in ['application','later-harvest']:
  e=old['O0'];rows={}
  for name in e.namelist():
   if name.endswith('/') or not(name.startswith(calendar+'/case/') or name==calendar+'/energy26.dat'):continue
   body=e.read(name);relative=name.removeprefix(calendar+'/');put(name,body,dict(**pins['original_E26']['O0'],member=name));rows[relative]=H(body)
  switches=preflight(out/calendar/'case',out/calendar/'energy26.dat');record['calendars'][calendar]=dict(files=rows,selectors=switches,original_parameters_and_manufactured_roles_unchanged=True)
 for opt in ['O0','O2']:record['routes'][opt]=q['contexts'][opt]
 if os.name!='nt':
  # Only validated original ELF executables acquire executable permission.
  for name in record['materialized']:
   p=out/name
   if p.read_bytes()[:4]==b'\x7fELF' and p.suffix not in ['.o','.so']:p.chmod(p.stat().st_mode|0o111)
 record['status']='MATCHING_NATIVE108_PROVIDER_LITERAL_OBJECTS_AND_ORIGINAL_E26_INPUTS_RECOVERED_NO_EXECUTION';(out/'PREPARED112.json').write_text(json.dumps(record,indent=2)+'\n');return record
