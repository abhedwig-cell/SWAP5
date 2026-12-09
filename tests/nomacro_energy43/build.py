"""Retain literal actual E40 products and E42 component; compile only new callers."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,contact,provider,emission,case,output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((previous/'BUILD.json').read_bytes());cm=json.loads((contact/'BUILD.json').read_bytes())
 compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==old['compiler_sha256']==cm['compiler_sha256']
 assert opt in ['O0','O2'];assert len(old['objects'])==92 and len(old['commands'])==9
 for p,sha in old['sources'].items():
  b=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+p],cwd=ROOT);assert sha in (H(b),H(b.replace(b'\n',b'\r\n')))
  if p.endswith('.f90'):assert N((ROOT/p).read_bytes())==b
 emitted=json.loads((emission/'EMITTED43.json').read_bytes());assert emitted['input_inventory']==dict(inputs.inventory(case))
 assert emitted['compiler_executions']==emitted['model_executions']==0;output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 excluded={'runtime.o','observer.o','swap.o','swap_main.o','macropore.o','original_temperature40.o'}
 assert excluded<=set(old['objects']);reused={};objects={}
 for name,sha in old['objects'].items():
  p=previous/name;assert H(p.read_bytes())==sha
  if name in excluded:continue
  q=output/name;shutil.copyfile(p,q);objects[name]=q
  inherited=old.get('reused_objects',{}).get(name)
  reused[name]=dict(sha256=sha,actual_B40_source=old['actual_source'],actual_B40_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),actual_original_metadata=inherited,actual_B40_compiler_product=name)
 assert len(objects)==86
 for name in ['mod_soil_energy08.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod']:
  assert (previous/name).read_bytes()==(contact/name).read_bytes()
 source='src/process/mod_open_atmosphere_phase_soil42.f90';assert N((ROOT/source).read_bytes())==subprocess.check_output(['git','cat-file','blob',cm['actual_source']+':'+source],cwd=ROOT)
 assert '-c' in cm['commands'][0] and any(str(x).replace('\\','/').endswith(source) for x in cm['commands'][0])
 assert H((contact/'9.o').read_bytes())==cm['objects']['9.o']
 q=output/'open_atmosphere42.o';shutil.copyfile(contact/'9.o',q);objects[q.name]=q
 shutil.copyfile(contact/'mod_open_atmosphere_phase_soil42.mod',output/'mod_open_atmosphere_phase_soil42.mod')
 reused[q.name]=dict(sha256=H(q.read_bytes()),actual_compiled_source=cm['actual_source'],unit_source=source,actual_flags=cm['flags'],actual_BUILD_sha256=H((contact/'BUILD.json').read_bytes()),original_object='9.o')
 changed=[]
 for p in emission.glob('*.f90'):
  b=p.read_bytes();assert H(N(b))==emitted['generated_closure'][p.name];(output/p.name).write_bytes(b)
  prior=previous/p.name.replace('original_temperature43','original_temperature40')
  if not prior.is_file() or N(prior.read_bytes())!=N(b):changed.append(p.name)
 assert set(changed)=={'swap.f90','swap_main.f90','macropore.f90','original_temperature43.f90'},changed
 # Same true calendar, including integral's embedded generated dependency.
 assert N((previous/'hybrid_age_output_state.f90').read_bytes())==N((emission/'hybrid_age_output_state.f90').read_bytes())
 assert N((previous/'integral.f90').read_bytes())==N((emission/'integral.f90').read_bytes())
 shutil.copytree(case,output/'producer-case')
 paths=['app/soil_energy43/runtime.f90',*[f'tests/nomacro_energy43/{n}' for n in ['observer.f90','build.py','emit.py','prepare.py','application.py','CONTRACT_PROSPECTIVE.md']]]
 meta=dict(status='BEFORE_COMPILE_EXPLICIT_RADIATIVE_OPEN_VAPOR_APPLICATION',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,changed_owner_optimization=opt,retained_baseline_optimization=old['optimization'],retained_baseline_has_different_optimization=old['optimization']!=opt or cm['optimization']!=opt,sources={p:H((ROOT/p).read_bytes()) for p in paths},input_inventory=dict(inputs.inventory(case)),generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},generated_normalized_closure=emitted['generated_closure'],original_E40_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_E40_actual_source=old['actual_source'],original_E42_BUILD_sha256=H((contact/'BUILD.json').read_bytes()),original_E42_actual_source=cm['actual_source'],reused_objects=reused,restart_publisher=old['restart_publisher'],runtime_sources=old['runtime_sources'],generation_provider_path=str(provider.resolve()),generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),old_qualified_periods_repeated=0,original_provider_recompiled=False,original_B1_numerical_bodies_recompiled=False,old_numerical_phase_units_recompiled=False,whole_SWAP_energy_qualified=False)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
 def command(cmd,label):
  commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2));assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];donor=list(old['actual_donor_flags'])
 assert sum(x in ['-O0','-O2'] for x in donor)==1;donor=[('-'+opt) if x in ['-O0','-O2'] else x for x in donor]
 for source,name in [('tests/nomacro_energy43/observer.f90','observer'),('app/soil_energy43/runtime.f90','runtime')]:
  command([str(compiler),*flags,*inc,'-c',str(ROOT/source),'-o',str(output/(name+'.o'))],name);objects[name+'.o']=output/(name+'.o')
 for name in ('macropore.f90','swap.f90','swap_main.f90','original_temperature43.f90'):
  command([str(compiler),*donor,*inc,'-c',str(output/name)],pathlib.Path(name).stem);objects[pathlib.Path(name).stem+'.o']=output/(pathlib.Path(name).stem+'.o')
 exe=host.executable(output,'energy43-donor');command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*map(str,objects.values()),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copy2(kernel,output/kernel.name);publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 meta.update(status='EXPLICIT_RADIATIVE_OPEN_VAPOR_APPLICATION_LINKED_NOT_MODEL_QUALIFIED',actual_donor_flags=donor,new_owner_flags=flags,objects={n:H(p.read_bytes()) for n,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()),compiler_executions=len(commands),production_model_executions=0,commands=commands)
 assert len(meta['objects'])==93 and len(commands)==7
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions','production_model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','contact','provider','emission','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();build(a.previous,a.contact,a.provider,a.emission,a.case,a.output,a.opt)
