"""Reuse actual E30/E33 products, compile only new application owner/callers."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,phase,provider,emission,case,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((previous/'BUILD.json').read_bytes());parent=json.loads((phase/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());opt=parent['optimization']
 assert pin==old['compiler_sha256']==parent['compiler_sha256'] and opt in ['O0','O2'] and old['optimization'] in ['O0','O2']
 for p,sha in old['sources'].items():
  b=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+p],cwd=ROOT);assert sha in (H(b),H(b.replace(b'\n',b'\r\n')))
  if p.endswith('.f90'):assert N((ROOT/p).read_bytes())==b
 for p in ['src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90']:
  b=subprocess.check_output(['git','cat-file','blob',parent['actual_source']+':'+p],cwd=ROOT);assert parent['sources'][p] in (H(b),H(b.replace(b'\n',b'\r\n'))) and N((ROOT/p).read_bytes())==b
 assert (previous/'mod_phase_energy13.mod').read_bytes()==(phase/'mod_phase_energy13.mod').read_bytes()
 emitted=json.loads((emission/'EMITTED34.json').read_bytes());assert emitted['input_inventory']==dict(inputs.inventory(case))
 assert emitted['compiler_executions']==emitted['model_executions']==0;output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name in ['mod_pure_water_phase31.mod','mod_open_water_phase33.mod']:shutil.copyfile(phase/name,output/name)
 reused={};objects={};excluded={'runtime.o','swap.o','swap_main.o','macropore.o','original_temperature30.o'}
 for name,sha in old['objects'].items():
  p=previous/name;assert H(p.read_bytes())==sha
  if name in excluded:continue
  target=output/name;shutil.copyfile(p,target);objects[name]=target;reused[name]=dict(sha256=sha,original_path=str(p),original_actual_compiled_source=old['actual_source'])
 for source,index,name in [('src/process/mod_pure_water_phase31.f90',1,'pure_water31.o'),('src/process/mod_open_water_phase33.f90',2,'open_water33.o')]:
  p=phase/(str(index)+'.o');sha=parent['objects'][p.name];assert H(p.read_bytes())==sha;target=output/name;shutil.copyfile(p,target);objects[name]=target;reused[name]=dict(sha256=sha,original_path=str(p),original_actual_compiled_source=parent['actual_source'],original_unit_source=source,original_flags=parent['flags'])
 changes=[]
 for p in emission.glob('*.f90'):
  b=p.read_bytes();assert H(N(b))==emitted['generated_closure'][p.name];(output/p.name).write_bytes(b)
  oldname=p.name.replace('original_temperature34','original_temperature30');prior=previous/oldname
  if not prior.is_file() or N(prior.read_bytes())!=N(b):changes.append(p.name)
 assert set(changes)=={'macropore.f90','swap.f90','swap_main.f90','original_temperature34.f90'},changes
 shutil.copytree(case,output/'producer-case')
 paths=['app/soil_energy34/runtime.f90','tests/nomacro_energy34/observer.f90','tests/nomacro_energy34/build.py','tests/nomacro_energy34/emit.py','tests/nomacro_energy34/prepare.py','tests/nomacro_energy34/application.py']
 meta=dict(status='BEFORE_COMPILE_NEW_OPEN_PHASE_APPLICATION',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,changed_owner_optimization=opt,retained_E30_optimization=old['optimization'],retained_baseline_has_different_optimization=old['optimization']!=opt,sources={p:H((ROOT/p).read_bytes()) for p in paths},input_inventory=dict(inputs.inventory(case)),generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},generated_normalized_closure=emitted['generated_closure'],original_E30_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_E30_actual_compiled_source=old['actual_source'],original_E33_BUILD_sha256=H((phase/'BUILD.json').read_bytes()),original_E33_actual_compiled_source=parent['actual_source'],reused_objects=reused,exact_E13_module_interface_sha256=H((previous/'mod_phase_energy13.mod').read_bytes()),restart_publisher=old['restart_publisher'],runtime_sources=old['runtime_sources'],generation_provider_path=str(provider.resolve()),generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),old_qualified_periods_repeated=0,original_provider_recompiled=False,original_kernel_recompiled=False,old_numerical_phase_units_recompiled=False,whole_SWAP_energy_qualified=False)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
 def command(cmd,label):
  commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2));assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];donor=list(old['actual_donor_flags'])
 assert sum(x in ['-O0','-O2'] for x in donor)==1 and '-'+old['optimization'] in donor
 donor=[('-'+opt) if x=='-'+old['optimization'] else x for x in donor]
 for source,name in [('tests/nomacro_energy34/observer.f90','observer'),('app/soil_energy34/runtime.f90','runtime')]:
  command([str(compiler),*flags,*inc,'-c',str(ROOT/source),'-o',str(output/(name+'.o'))],name);objects[name+'.o']=output/(name+'.o')
 for name in ('macropore.f90','swap.f90','swap_main.f90','original_temperature34.f90'):
  command([str(compiler),*donor,*inc,'-c',str(output/name)],pathlib.Path(name).stem);objects[pathlib.Path(name).stem+'.o']=output/(pathlib.Path(name).stem+'.o')
 exe=host.executable(output,'energy34-donor');command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*map(str,objects.values()),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copy2(kernel,output/kernel.name);publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 meta.update(status='NEW_OPEN_PHASE_APPLICATION_LINKED_NOT_MODEL_QUALIFIED',actual_donor_flags=donor,new_owner_flags=flags,objects={n:H(p.read_bytes()) for n,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()),compiler_executions=len(commands),production_model_executions=0,commands=commands)
 assert len(meta['objects'])==90 and len(commands)==7
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions','production_model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','phase','provider','emission','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();build(a.previous,a.phase,a.provider,a.emission,a.case,a.output)
