"""Exact current-host104 provider, parent and bare baseline custody; fail closed."""
import io,json,os,pathlib,shutil,sys,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H
ROOT=pathlib.Path(__file__).resolve().parents[2]
PIN=dict(data='7f1bb9523ab89102c452606b7982ed3c983c1599',path='integration/nomacro-science104/RAW/SCIENCE104_FOUR_NATIVE_FULL_SOIL_SURFACE_ENERGY_AND_FRESH_SIX_CONTEXT_READ_V1.zip',sha256='6c15dd501347196d57bfc2fe0809f4159ac1a2190e187534a6fbf805d8acbbac')
INPUT=dict(data='517788b042c1bca43de01c9f838666afe2b4ea64',path='integration/nomacro-science110/RAW/SCIENCE110_LOCAL_BRADEN_PUBLIC_PREFIX_ENERGY_ALLOCATED_TABLE_PRIVATE_AND_ORIGINAL_REFUSALS_V1.zip',sha256='8fab612004af70150b8071b64bbba710485ad043c3018bfb5be19e7c5d4bb35d')

def inputs(out):
 out.mkdir();archive=RetainedArchive(INPUT);rows={}
 for logical in archive.manifest['files']:
  if not logical.startswith('qualified-inputs/'):continue
  relative=logical.removeprefix('qualified-inputs/');p=out/relative
  assert not pathlib.PurePosixPath(relative).is_absolute() and '..' not in p.parts
  p.parent.mkdir(parents=True,exist_ok=True);b=archive.read(logical);p.write_bytes(b);rows[relative]=dict(sha256=H(b),retained=INPUT,locator=archive.read_rows[logical])
 (out/'CUSTODY110.json').write_text(json.dumps(rows,indent=2)+'\n');return rows

class OriginalHTTP:
 def __init__(self,z,custody):self.z=z;self.custody=custody;self.read_rows={}
 def read(self,name):
  b=self.z.read(name);self.read_rows[name]=dict(custody=self.custody,member=name,bytes=len(b),sha256=H(b));return b

def original_reader():
 archive=RetainedArchive(PIN);compiler=H(pathlib.Path(shutil.which('gfortran')).resolve().read_bytes())
 for row in archive.manifest['original_HTTP_cut']['artifacts']:
  raw=archive.read('original-http/'+str(row['id'])+'.zip');assert len(raw)==row['bytes'] and H(raw)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));q=json.loads(z.read('NATIVE104.json'))
  if q['compiler_sha256']!=compiler:continue
  custody=dict(archive=PIN,HTTP_artifact=row['id'],HTTP_sha256=row['sha256'],original_producer=q['actual_source'],actual_compiler_sha256=compiler)
  return OriginalHTTP(z,custody)
 raise ValueError('No accepted native104 compiler ABI matches actual compiler')

def restore_executable(path,sha256):
 """Actions ZIPs preserve bytes but flatten executable modes to0644."""
 assert H(path.read_bytes())==sha256
 if os.name!='nt':
  assert path.name in ['day_kernel','energy08-donor','energy22-donor','callback','rollback']
  assert path.read_bytes().startswith(b'\x7fELF')
  path.chmod(path.stat().st_mode|0o100)
 assert H(path.read_bytes())==sha256

def prepare(out,case):
 out.mkdir();archive=RetainedArchive(PIN);fc=pathlib.Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes());selected=None
 for row in archive.manifest['original_HTTP_cut']['artifacts']:
  raw=archive.read('original-http/'+str(row['id'])+'.zip');assert len(raw)==row['bytes'] and H(raw)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));q=json.loads(z.read('NATIVE104.json'))
  if q['compiler_sha256']==compiler:selected=(z,row,q);break
 if selected is None:raise ValueError('No accepted native104 compiler ABI matches actual compiler; never substitute foreign .mod, native or provider bytes')
 z,row,original=selected;assert original['status']=='NATIVE104_TWO_CURRENT_HOST_PUBLIC_SOIL_SURFACE_FIXED_ORIGIN_ENERGY_AND_NATIVE_COLD_PASS';custody=dict(archive=PIN,HTTP_artifact=row['id'],HTTP_sha256=row['sha256'],original_producer=original['actual_source'],actual_compiler_sha256=compiler);reader=OriginalHTTP(z,custody);rows={}
 mappings=[('provider-build/provider/',out/'provider')]+[(opt+'/build/parent/',out/('parent-'+opt)) for opt in ['O0','O2']]+[(opt+'/build/energy/',out/('literal-'+opt)) for opt in ['O0','O2']]
 for prefix,folder in mappings:
  folder.mkdir()
  for name in z.namelist():
   if not name.startswith(prefix) or name.endswith('/'):continue
   relative=name.removeprefix(prefix);assert '..' not in pathlib.PurePosixPath(relative).parts;b=reader.read(name);p=folder/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
   if p.name in ['day_kernel','energy08-donor','energy22-donor']:restore_executable(p,H(b))
   rows[p.relative_to(out).as_posix()]=reader.read_rows[name]
 # Invoke the actual unchanged provider validator: full original source,
 # generated inventory, object/library bytes, preparation source and toolchain.
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));import user_prepare
 user_prepare.validate(out/'provider')
 for opt in ['O0','O2']:
  meta=json.loads((out/('parent-'+opt)/'BUILD.json').read_bytes());identity=meta['identity'];user_prepare.validate_build(out/'provider',identity)
  assert identity['donor_flags'][0]==identity['kernel_flags'][0]=='-'+opt
  for name,pin in identity['kernel_sources']:assert H((ROOT/name).read_bytes())==pin
  for name,pin in meta['binding']['inputs'].items():assert H((case/name).read_bytes())==pin
  for name,pin in identity['donor_generated'].items():assert H((out/('parent-'+opt)/name).read_bytes())==pin
 report=dict(status='EXACT_NATIVE104_CURRENT_COMPILER_PROVIDER_SOURCE_FLAGS_INPUT_PARENT_REUSE_PASS_NO_COMPILE_OR_MODEL',custody=custody,files=rows,compiler_executions=0,model_executions=0,old_BUILD_producers_unmodified=True)
 (out/'REUSE110.json').write_text(json.dumps(report,indent=2)+'\n');return reader,report
