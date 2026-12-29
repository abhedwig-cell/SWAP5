"""Compile only the new shared-origin owner against exact retained interfaces."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(library,module,output,opt):
 scope=check();lm=json.loads((library/'BUILD.json').read_bytes());mm=json.loads((module/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());assert pin==lm['compiler_sha256']==mm['compiler_sha256'] and lm['owner_optimization']==mm['optimization']==opt
 for unit,actor in [('app/soil_energy47/owner.f90',lm['owner_actual_compilation_source']),('src/process/mod_terminal_phase_surface48.f90',mm['actual_source'])]:assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',actor+':'+unit)
 output.mkdir(exist_ok=False);mods={}
 for folder in [library,module]:
  for p in folder.glob('*.mod'):
   b=p.read_bytes();target=output/p.name
   if target.exists():assert target.read_bytes()==b,('Incompatible retained module interface',p.name)
   else:target.write_bytes(b)
   mods[p.name]=dict(bytes=len(b),sha256=H(b))
 assert H((module/'mod_terminal_phase_surface48.mod').read_bytes())==mm['module_sha256']
 source='app/soil_energy48/owner.f90';flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 meta=dict(status='BEFORE_SHARED_ORIGIN_OWNER_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,source=source,source_sha256=H((ROOT/source).read_bytes()),flags=flags,retained_interfaces=mods,original_bare_owner_compile_source=lm['owner_actual_compilation_source'],original_terminal_component_compile_source=mm['actual_source'],old_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');argv=[str(compiler),*flags,'-c',str(ROOT/source),'-o',str(output/'owner48.o')];q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/'compile.stdout').write_bytes(q.stdout);(output/'compile.stderr').write_bytes(q.stderr);meta.update(compiler_executions=1,argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr))
 if q.returncode==0:meta.update(status='SHARED_ORIGIN_OWNER_COMPILED_NOT_LINKED_OR_QUALIFIED',object_sha256=H((output/'owner48.o').read_bytes()),module_sha256=H((output/'mod_phase_bare_owner48.mod').read_bytes()))
 else:meta.update(status='SHARED_ORIGIN_OWNER_COMPILE_FAILURE_NO_QUALIFICATION')
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions','model_executions','returncode']});assert q.returncode==0,q.stderr.decode(errors='replace');return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['library','module','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.library,a.module,a.output,a.opt)
