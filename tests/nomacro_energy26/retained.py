"""Recover original per-host E24 objects without old model/physics compilation."""
import io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy25.inspect_retained import archive,DATA,SHA,H
from tests.nomacro_energy25.portable import PINS

def native(opt,pin):
 artifact,expected=PINS[(pin,opt)];outer=archive();body=outer.read('audit/'+artifact+'.zip');assert H(body)==expected
 inner=zipfile.ZipFile(io.BytesIO(body));assert inner.testzip() is None
 return inner,dict(original_data=DATA,original_RAW_sha256=SHA,original_HTTP_artifact=artifact,original_HTTP_sha256=expected,original_compiled_source='9a801a7e0fcb687f9c561612b8551f6c002a53a1',optimization=opt,compiler_sha256=pin)

def recover(output,opt):
 output.mkdir(exist_ok=False);pin=H(Path(shutil.which('gfortran')).read_bytes());z,receipt=native(opt,pin);files={}
 for name in z.namelist():
  if name.endswith('/'):continue
  wanted=name.startswith('native/case/') or (name.startswith('native/parent/') and (name.endswith(('.f90','.o','.mod','.dll','.so','.exe','BUILD.json')) or name=='native/parent/day_kernel')) or (name.startswith('native/energy/') and name.endswith(('.o','.mod','BUILD.json'))) or name.startswith(('native/provider/build/swap-obj/','native/provider/build/ttutil-obj/')) or name=='native/provider/build/swap-selected/MOD_cropdevelopment.f90'
  if not wanted:continue
  p=Path(name);assert not p.is_absolute() and '..' not in p.parts
  body=z.read(name);target=output/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  if sys.platform!='win32' and target.name in ('day_kernel',):target.chmod(target.stat().st_mode|0o111)
  files[name]=dict(bytes=len(body),sha256=H(body))
 receipt.update(files=files,actual_recovery_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_model_executions=0,original_legacy_compiles=0,original_modern_physics_compiles=0)
 (output/'REUSED.json').write_text(json.dumps(receipt,indent=2)+'\n');return output/'native',receipt
