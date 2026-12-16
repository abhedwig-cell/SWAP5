"""Read retained native artifacts without executing or recompiling a model."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DATA='8539a2462579f317f682fd06612713daddde7133'
RAW='integration/nomacro-energy24/RAW/ENERGY24_RAW_V1.zip'
SHA='48826bc85fdd0a0e1d6596e52bf00756ad2e6eb135b491a831b6c77e1015abd4'
H=lambda b:hashlib.sha256(b).hexdigest()
def archive():
 body=subprocess.check_output(['git','show',DATA+':'+RAW],cwd=ROOT);assert H(body)==SHA
 return zipfile.ZipFile(io.BytesIO(body))
def inspect(output):
 outer=archive();rows=[]
 for name in sorted(outer.namelist()):
  if not name.startswith('audit/') or not name.endswith('.zip'):continue
  raw=outer.read(name);inner=zipfile.ZipFile(io.BytesIO(raw));names=inner.namelist()
  build=json.loads(inner.read('native/energy/BUILD.json'))
  temp=inner.read('native/provider/build/swap-obj/temperature.o');assert H(temp)==build['original_temperature_object_sha256']
  if temp.startswith(b'\x7fELF'):
   from tests.nomacro_energy25.elf import expose
  else:
   from tests.nomacro_energy25.coff import expose
  visible,identity=expose(temp)
  d=output/Path(name).stem;d.mkdir(parents=True,exist_ok=False)
  (d/'VISIBILITY.json').write_text(json.dumps(identity,indent=2)+'\n')
  (d/'BUILD.json').write_text(json.dumps(build,indent=2)+'\n')
  rows.append(dict(artifact=name,original_http_sha256=H(raw),optimization=build['optimization'],compiler_sha256=build['compiler_sha256'],original_temperature_sha256=H(temp),format=identity['machine'],exact_inverse=identity['complete_exact_byte_inverse'],symbols=[q['symbol'] for q in identity['changes']],retained_runtime_files=sum(n.startswith(('native/energy/','native/provider/build/swap-obj/','native/provider/build/ttutil-obj/')) for n in names)))
 result=dict(status='RETAINED_NATIVE_OBJECT_VISIBILITY_CHECKED',data=DATA,raw_sha256=SHA,contexts=rows,compiler_executions=0,model_executions=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 import sys
 sys.path.insert(0,str(ROOT));inspect(Path(sys.argv[1]))
