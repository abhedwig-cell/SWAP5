"""Reuse actual numerical/owner products; compile only codec/probe and link."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,output,opt):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert bm['owner_optimization']==opt;compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==bm['compiler_sha256'];assert git('cat-file','blob',bm['owner_actual_compilation_source']+':app/soil_energy47/owner.f90')==git('cat-file','blob','HEAD:app/soil_energy47/owner.f90');output.mkdir(exist_ok=False);objects=[]
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name in [*[str(i)+'.o' for i in range(6)],'owner47.o']:
  b=(previous/name).read_bytes();assert H(b)==bm['objects'][name];(output/name).write_bytes(b);objects.append(output/name)
 record=dict(status='BEFORE_CODEC_COMPILE',actual_source=scope['actual_source'],actual_owner_compilation_source=bm['owner_actual_compilation_source'],compiler_sha256=pin,optimization=opt,numeric_baseline_optimization=bm['numeric_baseline_optimization'],whole_old_numeric_closure_O2_not_inferred=opt!=bm['numeric_baseline_optimization'],sources={p:H((ROOT/p).read_bytes()) for p in ['app/soil_energy47/codec.f90','tests/nomacro_energy47/codec_probe.f90','tests/nomacro_energy47/owner_probe_io.inc']},retained_objects={p.name:H(p.read_bytes()) for p in objects},retained_owner_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),numerical_model_executions=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n');flags=bm['flags'];calls=[]
 def run(cmd,label):
  cmd=list(map(str,cmd));p=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);calls.append(dict(argv=cmd,returncode=p.returncode));(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 for source,name in [('app/soil_energy47/codec.f90','codec47.o'),('tests/nomacro_energy47/codec_probe.f90','codec_probe47.o')]:run([compiler,*flags,'-I'+str(output),'-I'+str(ROOT/'tests/nomacro_energy47'),'-J'+str(output),'-c',ROOT/source,'-o',output/name],name);objects.append(output/name)
 exe=output/('codec_probe47.exe' if sys.platform=='win32' else 'codec_probe47');run([compiler,*flags,*objects,'-o',exe],'link');record.update(status='CODEC_AND_DRIVER_LINKED_NOT_TESTED',objects={p.name:H(p.read_bytes()) for p in objects},invocations=calls,compiler_executions=len(calls),executable_sha256=H(exe.read_bytes()));assert len(calls)==3;(output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','optimization','numeric_baseline_optimization','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous.resolve(),a.output.resolve(),a.opt)
