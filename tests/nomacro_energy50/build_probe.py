"""Three new compile/link calls; exact retained original numerical products."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
UNITS={'0.o':'src/process/mod_linear_mixture_sensible_storage.f90','1.o':'src/solver/mod_reference_linear_solver.f90','2.o':'src/process/mod_soil_energy08.f90','3.o':'app/soil_energy08/packet.f90','mod_phase_energy13.o':'src/process/mod_phase_energy13.f90','pure_water31.o':'src/process/mod_pure_water_phase31.f90','open_water33.o':'src/process/mod_open_water_phase33.f90','atmosphere39.o':'src/process/mod_atmosphere_phase_soil39.f90','observer.o':'tests/nomacro_energy43/observer.f90'}
MODS=['mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_soil_energy08_packet.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod','mod_open_phase43_observer.mod']
def build(previous,output,opt):
 scope=check();original=(previous/'BUILD.json').read_bytes();pm=json.loads(original)
 compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
 assert pm['compiler_sha256']==pin and pm['optimization']==opt
 for source in UNITS.values():assert git('cat-file','blob','HEAD:'+source)==git('cat-file','blob',pm['actual_source']+':'+source)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 normal=lambda f:[x for x in f if not x.startswith(('-J','-I'))]
 assert normal(pm['flags'])==normal(flags)
 output.mkdir(exist_ok=False);mods={};products={}
 for name in MODS:
  b=(previous/name).read_bytes();assert H(b)==pm['retained_interfaces'][name];(output/name).write_bytes(b);mods[name]=H(b)
 for name,source in UNITS.items():
  b=(previous/name).read_bytes();assert H(b)==pm['objects'][name];(output/name).write_bytes(b);products[name]=dict(source=source,sha256=H(b),retained_container_source=pm['actual_source'])
 (output/'RETAINED_BUILD.json').write_bytes(original)
 sources={p:H((ROOT/p).read_bytes())for p in ['src/process/mod_persistent_phase_soil50.f90','tests/nomacro_energy50/driver.f90']}
 meta=dict(status='BEFORE_PERSISTENT_PHASE_COMPONENT_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,sources=sources,retained_products=products,retained_interfaces=mods,original_retained_BUILD_sha256=H(original),accepted_retained_compiler_product_data='de2bff043e9c79d2c7f8a5c6cfd61cfc013e44af',original_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[]
 def command(args,label):
  q=subprocess.run(list(map(str,args)),cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  calls.append(dict(argv=list(map(str,args)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
  meta.update(status='PERSISTENT_PHASE_PROBE_BUILD_IN_PROGRESS'if q.returncode==0 else'PERSISTENT_PHASE_PROBE_BUILD_REFUSAL_NO_QUALIFICATION',invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,q.stderr.decode(errors='replace')
 command([compiler,*flags,'-c',ROOT/'src/process/mod_persistent_phase_soil50.f90','-o',output/'persistent50.o'],'component')
 command([compiler,*flags,'-c',ROOT/'tests/nomacro_energy50/driver.f90','-o',output/'driver50.o'],'driver')
 names=[*UNITS,'persistent50.o','driver50.o'];exe=output/('persistent50.exe'if sys.platform=='win32'else'persistent50')
 command([compiler,*flags,*[output/n for n in names],'-o',exe],'link')
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source']
 meta.update(status='PERSISTENT_PHASE_PROBE_LINKED_NOT_QUALIFIED',objects={n:H((output/n).read_bytes())for n in names},executable_sha256=H(exe.read_bytes()))
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
