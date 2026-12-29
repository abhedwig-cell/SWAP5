"""Compile only the new internal owner/cache/codec against exact retained products."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()

def build(library,component,output,opt,driver=False):
 scope=check();folders=[library,component];metas={str(p):json.loads((p/'BUILD.json').read_bytes())for p in folders}
 compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
 assert all(m['compiler_sha256']==pin and m['optimization']==opt for m in metas.values())
 output.mkdir(exist_ok=False);mods={};products={};objects=[]
 for folder in folders:
  m=metas[str(folder)]
  required= ['mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_soil_energy08_packet.mod','mod_bare_surface_energy15.mod','mod_bare_atmosphere_soil45.mod','mod_actual_water_thermal47.mod','mod_actual_water_thermal47_codec.mod','mod_owner_words48.mod'] if folder==library else ['mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod','mod_open_phase43_observer.mod','mod_persistent_phase_soil50.mod']
  for p in [folder/name for name in required]:
   b=p.read_bytes();expected=m['retained_interfaces'].get(p.name)
   if isinstance(expected,dict):expected=expected['sha256']
   # Own produced module is a compiled object interface; preserve its actual SHA too.
   if expected is not None:assert H(b)==expected,(p.name,'retained interface changed')
   target=output/p.name
   if target.exists():assert target.read_bytes()==b,('Incompatible retained interface',p.name)
   else:target.write_bytes(b)
   mods[p.name]=H(b)
 selections=[(library,[*(str(i)+'.o'for i in range(6)),'owner47.o','codec47.o','words48.o']),
  (component,['mod_phase_energy13.o','pure_water31.o','open_water33.o','atmosphere39.o','observer.o','persistent50.o'])]
 units={**{str(i)+'.o':s for i,s in enumerate(['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','app/soil_energy08/packet.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90'])},'owner47.o':'app/soil_energy47/owner.f90','codec47.o':'app/soil_energy47/codec.f90','words48.o':'app/soil_energy48/words.f90','mod_phase_energy13.o':'src/process/mod_phase_energy13.f90','pure_water31.o':'src/process/mod_pure_water_phase31.f90','open_water33.o':'src/process/mod_open_water_phase33.f90','atmosphere39.o':'src/process/mod_atmosphere_phase_soil39.f90','observer.o':'tests/nomacro_energy43/observer.f90','persistent50.o':'src/process/mod_persistent_phase_soil50.f90'}
 for folder,names in selections:
  m=metas[str(folder)]
  for name in names:
   b=(folder/name).read_bytes();expected=m['objects'][name];assert H(b)==expected,(folder,name)
   unit=units[name];assert git('cat-file','blob',m['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit),('Changed retained source',unit)
   target=output/name;target.write_bytes(b);objects.append(target)
   products[name]=dict(sha256=H(b),unit=unit,actual_container_source=m['actual_source'],original_BUILD_sha256=H((folder/'BUILD.json').read_bytes()),original_product_record=m.get('retained_products',{}).get(name),original_BUILD=m if name in ['words48.o','persistent50.o']else None)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 sources=['app/soil_energy50/owner.f90','app/soil_energy50/phase_codec.f90','app/soil_energy50/codec.f90'];names=['owner50.o','phase_codec50.o','codec50.o']
 if driver:sources+=['tests/nomacro_energy50/owner_driver.f90'];names+=['owner_driver50.o']
 meta=dict(status='BEFORE_INTERNAL_OWNER_CODEC_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,sources={s:H((ROOT/s).read_bytes())for s in sources},retained_products=products,retained_interfaces=mods,original_numeric_models_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 def run(argv,label):
  argv=list(map(str,argv));q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  calls.append(dict(argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
  meta.update(invocations=calls,compiler_executions=len(calls),status='INTERNAL_OWNER_BUILD_PROGRESS'if q.returncode==0 else'INTERNAL_OWNER_COMPILE_OR_LINK_REFUSAL_NOT_QUALIFIED')
  (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
 for s,name in zip(sources,names):
  target=output/name;run([compiler,*flags,'-c',ROOT/s,'-o',target],name);objects.append(target)
 if driver:
  exe=output/('owner50.exe'if sys.platform=='win32'else'owner50');run([compiler,*flags,*objects,'-o',exe],'link');meta['executable_sha256']=H(exe.read_bytes())
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source']
 meta.update(status='INTERNAL_OWNER_CODEC_COMPILED_NOT_QUALIFIED'if not driver else'INTERNAL_OWNER_PROBE_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes())for p in objects})
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['library','component','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--driver',action='store_true');a=p.parse_args();build(a.library,a.component,a.output,a.opt,a.driver)
