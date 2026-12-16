"""Reuse actual unchanged primitive/module products; compile and link new caller."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
UNITS={'mod_linear_mixture_sensible_storage.o':'src/process/mod_linear_mixture_sensible_storage.f90','mod_reference_linear_solver.o':'src/solver/mod_reference_linear_solver.f90','mod_soil_energy08.o':'src/process/mod_soil_energy08.f90','packet.o':'app/soil_energy08/packet.f90','mod_phase_energy13.o':'src/process/mod_phase_energy13.f90','pure_water31.o':'src/process/mod_pure_water_phase31.f90','open_water33.o':'src/process/mod_open_water_phase33.f90','atmosphere39.o':'src/process/mod_atmosphere_phase_soil39.f90','observer.o':'tests/nomacro_energy43/observer.f90'}
def build(previous,module,output,opt):
 scope=check();pm_body=(previous/'BUILD.json').read_bytes();pm=json.loads(pm_body);cm_body=(module/'BUILD.json').read_bytes();cm=json.loads(cm_body);compiler=pathlib.Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());assert pin==pm['compiler_sha256']==cm['compiler_sha256'] and pm['optimization']==cm['optimization']==opt
 assert cm['returncode']==0 and cm['model_calls']==0 and cm['compiler_calls']==1;unit='src/process/mod_terminal_phase_surface48.f90';assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',cm['actual_source']+':'+unit)
 output.mkdir(exist_ok=False);mods={};objects={};reused={}
 for name,p in cm['retained_interface_images'].items():
  b=(module/name).read_bytes();assert H(b)==p['sha256'];(output/name).write_bytes(b);mods[name]=p
 for name in ['mod_soil_energy08_packet.mod','mod_open_phase43_observer.mod']:
  b=(previous/name).read_bytes();(output/name).write_bytes(b);mods[name]=dict(sha256=H(b),bytes=len(b))
 b=(module/'mod_terminal_phase_surface48.mod').read_bytes();assert H(b)==cm['module_sha256'];(output/'mod_terminal_phase_surface48.mod').write_bytes(b)
 for name,source in UNITS.items():
  b=(previous/name).read_bytes();assert H(b)==pm['objects'][name] and git('cat-file','blob','HEAD:'+source)==git('cat-file','blob',pm['actual_source']+':'+source);target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=H(b),unit=source,actual_previous_build_source=pm['actual_source'],actual_previous_BUILD_sha256=H(pm_body),original_metadata=pm['reused_objects'].get(name),selected_product_optimization=pm['optimization'])
 b=(module/'terminal48.o').read_bytes();assert H(b)==cm['object_sha256'];(output/'terminal48.o').write_bytes(b);objects['terminal48.o']=output/'terminal48.o';reused['terminal48.o']=dict(sha256=H(b),actual_compile_source=cm['actual_source'],actual_BUILD_sha256=H(cm_body),flags=cm['flags'])
 encoder_source='tests/nomacro_energy43/observer.f90';body=git('cat-file','blob',pm['actual_source']+':'+encoder_source);assert pm['sources'][encoder_source] in [H(body),H(body.replace(b'\n',b'\r\n'))]
 nm=pathlib.Path(shutil.which('nm') or 'C:/msys64/ucrt64/bin/nm.exe');symbols=subprocess.check_output([nm,'--defined-only',output/'observer.o']);(output/'ENCODER_SYMBOLS.stdout').write_bytes(symbols);assert b'__mod_open_phase43_observer_MOD_save' in symbols and b'__mod_open_phase43_observer_MOD_initial_packet' in symbols and b'__mod_open_phase40_observer_MOD_save' not in symbols
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 source='tests/nomacro_energy48/driver.f90';meta=dict(status='BEFORE_NEW_TERMINAL_DRIVER_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,sources={source:H((ROOT/source).read_bytes())},retained_products=reused,retained_interface_images=mods,original_B1_and_primitive_units_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
 def command(argv,label):
  q=subprocess.run(list(map(str,argv)),cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);commands.append(dict(argv=list(map(str,argv)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));meta.update(compiler_executions=len(commands),invocations=commands);(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
 target=output/'driver48.o';command([compiler,*flags,'-c',ROOT/source,'-o',target],'driver');objects[target.name]=target;exe=output/('terminal48.exe' if sys.platform=='win32' else 'terminal48');command([compiler,*flags,*objects.values(),'-o',exe],'link');assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='NEW_TERMINAL_PROBE_LINKED_NOT_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},executable_sha256=H(exe.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions','model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','module','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.module,a.output,a.opt)
