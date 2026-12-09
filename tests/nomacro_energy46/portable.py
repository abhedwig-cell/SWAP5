"""New thermal control only; never rerun original water or closed old owners."""
import argparse,hashlib,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy46 import source,retained,emit,build,qualify
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());retained.recover(output/'retained',pin,opt);emit.emit(output/'inputs');build.build(output/'retained',output/'build',opt);execution=qualify.execute(output/'build',output/'inputs',output/'trial');return qualify.audit(output/'build',output/'inputs',output/'trial',execution)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
