"""Link one current owner/codec probe with exact retained numerical products."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(library,primitive,module,owner,cache,output,opt):
 scope=check();compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());folders=[library,primitive,module,owner,cache];metas={str(p):json.loads((p/'BUILD.json').read_bytes())for p in folders}
 assert all(m['compiler_sha256']==pin and m['optimization']==opt for m in metas.values());output.mkdir(exist_ok=False);mods={};products={};objects=[]
 for folder in folders:
  for p in folder.glob('*.mod'):
   b=p.read_bytes();target=output/p.name
   if target.exists():assert target.read_bytes()==b,('Incompatible retained interface',p.name)
   else:target.write_bytes(b)
   mods[p.name]=H(b)
 selections=[(library,[*(str(i)+'.o'for i in range(6)),'owner47.o','codec47.o']),(primitive,['mod_phase_energy13.o','pure_water31.o','open_water33.o','atmosphere39.o','packet.o','observer.o']),(module,['terminal48.o']),(owner,['owner48.o']),(cache,['words48.o','phase_codec48.o'])]
 units={**{str(i)+'.o':s for i,s in enumerate(['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','app/soil_energy08/packet.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90'])},'owner47.o':'app/soil_energy47/owner.f90','codec47.o':'app/soil_energy47/codec.f90','mod_phase_energy13.o':'src/process/mod_phase_energy13.f90','pure_water31.o':'src/process/mod_pure_water_phase31.f90','open_water33.o':'src/process/mod_open_water_phase33.f90','atmosphere39.o':'src/process/mod_atmosphere_phase_soil39.f90','packet.o':'app/soil_energy08/packet.f90','observer.o':'tests/nomacro_energy43/observer.f90','terminal48.o':'src/process/mod_terminal_phase_surface48.f90','owner48.o':'app/soil_energy48/owner.f90','words48.o':'app/soil_energy48/words.f90','phase_codec48.o':'app/soil_energy48/phase_codec.f90'}
 for folder,names in selections:
  m=metas[str(folder)]
  for name in names:
   b=(folder/name).read_bytes();expected=m.get('objects',{}).get(name)or m.get('object_sha256');assert H(b)==expected,(folder,name)
   actor=m['actual_source'];unit=units[name];assert git('cat-file','blob',actor+':'+unit)==git('cat-file','blob','HEAD:'+unit),('Changed retained source',unit)
   target=output/name;target.write_bytes(b);products[name]=dict(sha256=H(b),unit=unit,original_BUILD_sha256=H((folder/'BUILD.json').read_bytes()),actual_container_source=actor,original_BUILD=m)
   # 3.o is the identical packet source compiled in the E47 library. Keep its
   # exact product; do not link the B43 copy of those same external symbols.
   if name!='packet.o':objects.append(target)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 sources=['app/soil_energy48/codec.f90','tests/nomacro_energy48/owner_driver.f90'];meta=dict(status='BEFORE_CURRENT_OWNED_PROBE_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,sources={s:H((ROOT/s).read_bytes())for s in sources},retained_products=products,retained_interfaces=mods,original_numeric_models_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 def run(argv,label):
  argv=list(map(str,argv));p=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);calls.append(dict(argv=argv,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));meta.update(invocations=calls,compiler_executions=len(calls),status='CURRENT_PROBE_BUILD_IN_PROGRESS'if p.returncode==0 else'CURRENT_PROBE_BUILD_FAILED_NO_QUALIFICATION');(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 for s,name in zip(sources,['codec48.o','owner_driver48.o']):
  target=output/name;run([compiler,*flags,'-c',ROOT/s,'-o',target],name);objects.append(target)
 exe=output/('owner48.exe'if sys.platform=='win32'else'owner48');run([compiler,*flags,*objects,'-o',exe],'link');assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='CURRENT_OWNED_PROBE_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes())for p in objects},executable_sha256=H(exe.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['library','primitive','module','owner','cache','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.library,a.primitive,a.module,a.owner,a.cache,a.output,a.opt)
