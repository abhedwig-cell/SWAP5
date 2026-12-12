"""Only new affected native contact interfaces, exact prior compiler products."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy29 import source,control,prepare,build,application,qualify
from tests.nomacro_energy28.reuse import recover
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n')
 pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());z,provenance=control.retained(pin,opt)
 previous=output/'previous';previous.mkdir()
 # Exact original receipt/source/object bytes. Extraction changes no old receipt.
 inventory={}
 for name in z.namelist():
  if name.endswith('/'):continue
  if name.startswith('build/'):relative=name
  elif name.startswith('scenario/case/'):relative='case/'+name.removeprefix('scenario/case/')
  elif name=='scenario/energy28.dat':relative='energy28.dat'
  elif name=='recovered/REUSED.json':relative='REUSED.json'
  else:continue
  p=pathlib.PurePosixPath(relative);assert not p.is_absolute() and '..' not in p.parts
  body=z.read(name);target=previous/pathlib.Path(relative);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  if sys.platform!='win32' and target.name in ('energy28-donor','day_kernel'):target.chmod(target.stat().st_mode|0o111)
  inventory[relative]=dict(sha256=H(body),original_member=name)
 (output/'PREVIOUS.json').write_text(json.dumps(dict(provenance=provenance,inventory=inventory),indent=2)+'\n')
 recover(output/'recovered',opt)
 control.prepare(output/'control',pin,opt)
 prepare.prepare(previous,output/'control/CONTROL.json',output/'scenario')
 case=output/'scenario/case';forcing=output/'scenario/energy29.dat'
 build.build(previous/'build',case,forcing,output/'recovered/provider',output/'build')
 application.run(output/'build',case,forcing,output/'full',3)
 result=qualify.qualify(output/'build',case,forcing,output/'suite',output/'full',output/'control/ORIGINAL_E28_WATER_PACKETS.txt')
 result.update(actual_scientific_source=scope['actual_head'],optimization=opt,compiler_sha256=pin,old_legacy_units_compiled=0,old_kernel_compiled=False,original_E28=provenance,source_preservation=scope['status'])
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
