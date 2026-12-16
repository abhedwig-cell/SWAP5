"""Compile/link only the new caller with exact retained numerical products."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
UNITS={'0.o':'src/process/mod_linear_mixture_sensible_storage.f90','1.o':'src/solver/mod_reference_linear_solver.f90','2.o':'src/process/mod_soil_energy08.f90','3.o':'app/soil_energy08/packet.f90','mod_phase_energy13.o':'src/process/mod_phase_energy13.f90','pure_water31.o':'src/process/mod_pure_water_phase31.f90','open_water33.o':'src/process/mod_open_water_phase33.f90','atmosphere39.o':'src/process/mod_atmosphere_phase_soil39.f90','observer.o':'tests/nomacro_energy43/observer.f90'}
def build(previous,module,output,opt):
 scope=check();pm=json.loads((previous/'BUILD.json').read_bytes());mm=json.loads((module/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());assert pin==pm['compiler_sha256']==mm['compiler_sha256']and pm['optimization']==mm['optimization']==opt;unit='src/process/mod_terminal_liquid_soil49.f90';assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',mm['actual_source']+':'+unit);output.mkdir(exist_ok=False);mods={};products={};objects=[]
 for folder in [module,previous]:
  for p in folder.glob('*.mod'):
   b=p.read_bytes();target=output/p.name
   if target.exists():assert target.read_bytes()==b,('Incompatible retained interface',p.name)
   else:target.write_bytes(b)
   mods[p.name]=H(b)
 for name,source in UNITS.items():
  b=(previous/name).read_bytes();assert H(b)==pm['objects'][name]and git('cat-file','blob','HEAD:'+source)==git('cat-file','blob',pm['actual_source']+':'+source);target=output/name;target.write_bytes(b);objects.append(target);products[name]=dict(sha256=H(b),unit=source,actual_retained_container_source=pm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_product_record=pm['retained_products'][name])
 b=(module/'terminal49.o').read_bytes();assert H(b)==mm['object_sha256'];(output/'terminal49.o').write_bytes(b);objects.append(output/'terminal49.o');products['terminal49.o']=dict(sha256=H(b),actual_compile_source=mm['actual_source'],actual_BUILD_sha256=H((module/'BUILD.json').read_bytes()))
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 source='tests/nomacro_energy49/driver.f90';meta=dict(status='BEFORE_INTERNAL_RECEIVER_CALLER_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,source=source,source_sha256=H((ROOT/source).read_bytes()),flags=flags,retained_products=products,retained_interfaces=mods,original_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 def command(argv,label):
  argv=list(map(str,argv));q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);calls.append(dict(argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));meta.update(invocations=calls,compiler_executions=len(calls),status='INTERNAL_RECEIVER_CALLER_BUILD_IN_PROGRESS'if q.returncode==0 else'INTERNAL_RECEIVER_CALLER_BUILD_FAILURE_NO_QUALIFICATION');(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert q.returncode==0,q.stderr.decode(errors='replace')
 target=output/'driver49.o';command([compiler,*flags,'-c',ROOT/source,'-o',target],'driver');objects.append(target);exe=output/('terminal49.exe'if sys.platform=='win32'else'terminal49');command([compiler,*flags,*objects,'-o',exe],'link');assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='INTERNAL_RECEIVER_PROBE_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes())for p in objects},executable_sha256=H(exe.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','module','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.module,a.output,a.opt)
