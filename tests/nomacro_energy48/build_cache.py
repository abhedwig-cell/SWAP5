"""Compile new memory codecs only; retain exact compiler and source identities."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,output,opt):
 scope=check();pm=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==pm['compiler_sha256'] and pm['optimization']==opt
 output.mkdir(exist_ok=False);mods={}
 for p in previous.glob('*.mod'):
  b=p.read_bytes();(output/p.name).write_bytes(b);mods[p.name]=H(b)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 sources=['app/soil_energy48/words.f90','app/soil_energy48/phase_codec.f90'];meta=dict(status='BEFORE_PHASE_CACHE_CODEC_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=H(compiler.read_bytes()),optimization=opt,flags=flags,sources={s:H((ROOT/s).read_bytes())for s in sources},retained_interfaces=mods,original_interface_BUILD=pm,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 for s,name in zip(sources,['words48.o','phase_codec48.o']):
  argv=[str(compiler),*flags,'-c',str(ROOT/s),'-o',str(output/name)];p=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/(name+'.stdout')).write_bytes(p.stdout);(output/(name+'.stderr')).write_bytes(p.stderr);calls.append(dict(argv=argv,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));meta.update(invocations=calls,compiler_executions=len(calls),status='CODEC_COMPILE_IN_PROGRESS'if p.returncode==0 else'CODEC_COMPILE_FAILURE_NO_QUALIFICATION');(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert p.returncode==0,p.stderr.decode(errors='replace')
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='PHASE_CACHE_CODEC_COMPILED_NOT_LINKED_OR_QUALIFIED',objects={name:H((output/name).read_bytes())for name in ['words48.o','phase_codec48.o']});(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
