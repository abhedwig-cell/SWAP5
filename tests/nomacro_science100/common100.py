"""Exact qualified-program/input binding; no compiler products rebuilt."""
import copy,io,json,os,re,shutil,subprocess,sys,zipfile
from functools import lru_cache
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
CONTRACT='tests/nomacro_science100/PROSPECTIVE_ORIGINAL_FULL_PROFILES100_V1.json'
def contract():return json.loads((R/CONTRACT).read_bytes())
def replace_setting(text,key,value):
 pattern=r'(?im)^(\s*'+re.escape(key)+r'\s*=\s*)[^!\r\n]+'
 text,count=re.subn(pattern,lambda m:m.group(1)+value+' ',text);assert count==1,(key,count);return text
def input_text(original,label):
 text=original.decode('cp1252').replace('\r\n','\n').replace('\r','\n')
 text=replace_setting(text,'SWEND','1');text=replace_setting(text,'SWENDTYPE','2')
 if label=='hot-day1':text=replace_setting(text,'TEND','2002-05-10')
 elif label=='cold-day2':
  text=replace_setting(text,'TSTART','2002-05-11');text=replace_setting(text,'SWINCO','3');text=replace_setting(text,'INIFIL',"'restart.end'");assert not re.search(r'(?im)^\s*SWINITYPE\s*=',text);text+='\n SWINITYPE = 2\n'
 else:assert label=='full-two-day'
 return text

@lru_cache(maxsize=12)
def qualified_program(data,path,sha,logical,nested):
 ar=RetainedArchive(dict(data=data,path=path,sha256=sha));body=ar.read(logical)
 if nested:
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;body=z.read(nested)
 return body
def program_bytes(proof):
 p=proof['program_locator'];pin=p['custody'];body=qualified_program(pin['data'],pin['path'],pin['sha256'],p['logical_member'],p.get('nested_zip_member',''));assert H(body)==proof['executable_sha256'];return body

def identity_guard(b,opt,current,expected_source,native=False):
 assert b['optimization']==opt,'QUALIFIED_PROGRAM_OPTIMIZATION'
 assert b['actual_source']==expected_source,'QUALIFIED_PROGRAM_SOURCE'
 assert b['compiler_sha256']==current['compiler_sha256'],'QUALIFIED_PROGRAM_COMPILER_BYTES'
 assert b['compiler_version']==current['compiler_version'],'QUALIFIED_PROGRAM_COMPILER_VERSION'
 expected={k:v['sha256'] for k,v in b['current_runtime'].items()} if native else b['current_runtime_DLL_sha256']
 assert current['runtime_sha256']==expected,'QUALIFIED_PROGRAM_RUNTIME_BYTES'
 if native:
  for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion']:assert b['actual_host'][k] is not None and b['actual_host'][k]==current['actual_host'][k],('QUALIFIED_PROGRAM_NATIVE_IMAGE',k)
def reuse_controls(b,opt,current,expected_source,native=False):
 cases=[]
 for key,value in [('optimization','O2' if opt=='O0' else 'O0'),('actual_source','0'*40),('compiler_sha256','0'*64),('compiler_version','unqualified compiler')]:
  q=copy.deepcopy(b);q[key]=value;cases.append((key,q))
 q=copy.deepcopy(b)
 if native:q['current_runtime'][next(iter(q['current_runtime']))]['sha256']='0'*64
 else:q['current_runtime_DLL_sha256'][next(iter(q['current_runtime_DLL_sha256']))]='0'*64
 cases.append(('runtime_bytes',q))
 if native:
  q=copy.deepcopy(b);q['actual_host']['ImageVersion']='unqualified image';cases.append(('native_image_version',q))
 rows=[]
 for label,q in cases:
  try:identity_guard(q,opt,current,expected_source,native)
  except AssertionError:rows.append(dict(name=label,refused_before_model=True))
  else:raise AssertionError(('Accepted unqualified whole-program reuse descriptor',label))
 return rows

def local_provider(root,opt):
 c=contract();pin=c['local99'];ar=RetainedArchive(pin);prefix='local-'+opt+'/';body=(root/'BUILD_EXECUTION99.json').read_bytes();assert body==ar.read(prefix+'BUILD_EXECUTION99.json');b=json.loads(body)
 assert b['status']=='ORIGINAL99_FULL_TWO_DAY_AND_NATIVE_SPLIT_CONTINUATION_NORMAL_COMPLETION_INDEPENDENT_ENERGY_READ_PENDING' and b['actual_compiles']==b['actual_links']==1 and b['actual_model_processes']==3
 source=pin['actual_source'];fc=Path(shutil.which('gfortran')).resolve();query=[str(fc),'--version'];version=subprocess.check_output(query,text=True)
 current=dict(compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,runtime_sha256={p.name:H(p.read_bytes()) for p in fc.parent.glob('*.dll')})
 identity_guard(b,opt,current,source);controls=reuse_controls(b,opt,current,source)
 path='tests/nomacro_science99/original_warm_callback99.f90';assert git('show','HEAD:'+path)==git('show',source+':'+path)==(root/'original_warm_callback99.f90').read_bytes() and H(git('show',source+':'+path))==b['new_callback_source_sha256']
 for path in ['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90']:assert git('show','HEAD:'+path)==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path)
 verified=0;opened={}
 for key,row in ar.manifest['old_verified_product_locators'].items():
  if not key.startswith(opt+'/'):continue
  p=row['custody']
  if p['data'] not in opened:opened[p['data']]=RetainedArchive(p)
  raw=opened[p['data']].read(row['logical_member']);assert len(raw)==row['bytes'] and H(raw)==row['sha256'];verified+=1
 assert verified==289
 exe=root/'original99-corrected-full.exe';raw=exe.read_bytes();assert raw==ar.read(prefix+'original99-corrected-full.exe') and H(raw)==b['executable_sha256']
 proof=dict(status='QUALIFIED99_LOCAL_WHOLE_PROGRAM_SOURCE_COMPILER_RUNTIME_AND_ORIGINAL_OBJECTS_VERIFIED',optimization=opt,actual_program_source99=source,qualified_original99_build=b,program_locator=dict(custody=pin,logical_member=prefix+'original99-corrected-full.exe'),executable_sha256=H(raw),new_compiles=0,new_links=0,compiler_identity_queries=[dict(argv=query,stdout=version)],current_identity=current,original_provider_object_and_module_bodies_actually_read=verified,reuse_negative_controls=controls,native_whole_executable_reuse=False,unverified_archival_ABI_reuse=False,compiler_products_or_physical_source_changed=False)
 assert program_bytes(proof)==raw;return exe,proof
