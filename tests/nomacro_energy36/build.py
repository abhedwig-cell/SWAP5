"""Reuse actual E35 and E32 products, compile only new application owner/callers."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,contact,provider,emission,case,output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 assert pin==old['compiler_sha256'] and opt in ['O0','O2'] and old['optimization'] in ['O0','O2']
 for p,sha in old['sources'].items():
  b=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+p],cwd=ROOT);assert sha in (H(b),H(b.replace(b'\n',b'\r\n')))
  if p.endswith('.f90'):assert N((ROOT/p).read_bytes())==b
 # Resolve the original numerical compilation chain from accepted Git bytes,
 # retaining E35's original borrowing-field mislabel as an original record.
 from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
 from tests.nomacro_energy35.retained import PINS
 import io,zipfile
 target=old['original_E34_BUILD_sha256']
 if pin not in [WIN,UBUNTU]:
  raw=archive('9e75b04eb5dc7dbec03b2077ffe04108169cbbf6','integration/nomacro-energy34/RAW/ENERGY34_HISTORY_RAW_V1.zip','f50de3d0edd5f63ee88ece18f2b10060864c4c87c4a3e536fbe4bac312f594b2')
  body=raw.read('payload/'+target)
 else:
  raw=archive('9e75b04eb5dc7dbec03b2077ffe04108169cbbf6','integration/nomacro-energy34/RAW/ENERGY34_CURRENT_RAW_V1.zip','fb2445b89230aa24c29ab637b5193ab6620be86dc9e6469361d497b021578c92')
  native=zipfile.ZipFile(io.BytesIO(raw.read('native-main/'+PINS[(pin,old['optimization'])]+'.zip')));assert native.testzip() is None;body=native.read('build/BUILD.json')
 assert H(body)==target;origin=json.loads(body);assert origin['compiler_sha256']==pin
 numerical=set(old['objects'])-{'runtime.o','swap.o','swap_main.o','macropore.o','original_temperature35.o','observer.o','hybrid_age_output_state.o','integral.o'}
 assert len(numerical)==82
 for name in numerical:assert old['objects'][name]==origin['objects'][name]
 cmeta=json.loads((contact/'BUILD.json').read_bytes());assert cmeta['compiler_sha256']==pin and cmeta['optimization']==opt
 for name in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod']:assert (previous/name).read_bytes()==(contact/name).read_bytes()
 cb=subprocess.check_output(['git','cat-file','blob',cmeta['actual_source']+':src/process/mod_phase_soil_contact32.f90'],cwd=ROOT)
 assert cmeta['sources']['src/process/mod_phase_soil_contact32.f90'] in [H(cb),H(cb.replace(b'\n',b'\r\n'))]
 assert N((ROOT/'src/process/mod_phase_soil_contact32.f90').read_bytes())==cb
 emitted=json.loads((emission/'EMITTED36.json').read_bytes());assert emitted['input_inventory']==dict(inputs.inventory(case))
 assert emitted['compiler_executions']==emitted['model_executions']==0;output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 shutil.copyfile(contact/'mod_phase_soil_contact32.mod',output/'mod_phase_soil_contact32.mod')
 reused={};objects={};excluded={'runtime.o','swap.o','swap_main.o','macropore.o','original_temperature35.o','observer.o','hybrid_age_output_state.o','integral.o'}
 for name,sha in old['objects'].items():
  p=previous/name;assert H(p.read_bytes())==sha
  if name in excluded:continue
  target=output/name;shutil.copyfile(p,target);objects[name]=target;reused[name]=dict(origin['reused_objects'][name],borrowed_E35_source=old['actual_source'],original_path=str(p))
 original=contact/'6.o';sha=cmeta['objects']['6.o'];assert H(original.read_bytes())==sha
 target_object=output/'phase_soil32.o';shutil.copyfile(original,target_object);objects['phase_soil32.o']=target_object
 reused['phase_soil32.o']=dict(sha256=sha,original_path=str(original),original_actual_compiled_source=cmeta['actual_source'],original_unit_source='src/process/mod_phase_soil_contact32.f90',original_flags=cmeta['flags'])
 changes=[]
 for p in emission.glob('*.f90'):
  b=p.read_bytes();assert H(N(b))==emitted['generated_closure'][p.name];(output/p.name).write_bytes(b)
  oldname=p.name.replace('original_temperature36','original_temperature35');prior=previous/oldname
  if not prior.is_file() or N(prior.read_bytes())!=N(b):changes.append(p.name)
 assert set(changes)=={'macropore.f90','swap.f90','swap_main.f90','original_temperature36.f90','hybrid_age_output_state.f90'},changes
 # The changed generated calendar has exactly its actual case-origin constant.
 before=N((previous/'hybrid_age_output_state.f90').read_bytes()).decode();after=N((emission/'hybrid_age_output_state.f90').read_bytes()).decode()
 import re
 pattern=r'(?m)^real\(8\),parameter::original_output_start_clock=[0-9]+d0$'
 assert len(re.findall(pattern,before))==len(re.findall(pattern,after))==1
 assert re.sub(pattern,'EXPLICIT_CASE_ORIGIN',before)==re.sub(pattern,'EXPLICIT_CASE_ORIGIN',after)
 for p in emission.glob('*.f90'):
  if p.name not in ['hybrid_age_output_state.f90','integral.f90']:assert b'original_output_start_clock' not in p.read_bytes()
 shutil.copytree(case,output/'producer-case')
 paths=['app/soil_energy36/runtime.f90','tests/nomacro_energy36/observer.f90','tests/nomacro_energy36/build.py','tests/nomacro_energy36/emit.py','tests/nomacro_energy36/prepare.py','tests/nomacro_energy36/application.py']
 meta=dict(status='BEFORE_COMPILE_NEW_RESOLVED_PHASE_SOIL_CONTACT_APPLICATION',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,changed_owner_optimization=opt,retained_baseline_optimization=old['optimization'],retained_E30_optimization=old.get('retained_E30_optimization',old['optimization']),retained_baseline_has_different_optimization=old['optimization']!=opt or old.get('retained_E30_optimization',old['optimization'])!=opt,sources={p:H((ROOT/p).read_bytes()) for p in paths},input_inventory=dict(inputs.inventory(case)),generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},generated_normalized_closure=emitted['generated_closure'],original_E35_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_E35_actual_source=old['actual_source'],resolved_E34_numerical_origin_BUILD_sha256=H(body),original_E32_BUILD_sha256=H((contact/'BUILD.json').read_bytes()),original_E32_actual_compiled_source=cmeta['actual_source'],reused_objects=reused,exact_E13_module_interface_sha256=H((previous/'mod_phase_energy13.mod').read_bytes()),restart_publisher=old['restart_publisher'],runtime_sources=old['runtime_sources'],generation_provider_path=str(provider.resolve()),generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),old_qualified_periods_repeated=0,original_provider_recompiled=True,recompiled_provider_units=['integral.f90'],original_B1_numerical_bodies_recompiled=False,original_kernel_recompiled=False,old_numerical_phase_units_recompiled=False,whole_SWAP_energy_qualified=False)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
 def command(cmd,label):
  commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2));assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];donor=list(old['actual_donor_flags'])
 assert sum(x in ['-O0','-O2'] for x in donor)==1 and '-'+old['optimization'] in donor
 donor=[('-'+opt) if x=='-'+old['optimization'] else x for x in donor]
 for source,name in [('tests/nomacro_energy36/observer.f90','observer'),('app/soil_energy36/runtime.f90','runtime')]:
  command([str(compiler),*flags,*inc,'-c',str(ROOT/source),'-o',str(output/(name+'.o'))],name);objects[name+'.o']=output/(name+'.o')
 for name in ('hybrid_age_output_state.f90','integral.f90','macropore.f90','swap.f90','swap_main.f90','original_temperature36.f90'):
  command([str(compiler),*donor,*inc,'-c',str(output/name)],pathlib.Path(name).stem);objects[pathlib.Path(name).stem+'.o']=output/(pathlib.Path(name).stem+'.o')
 exe=host.executable(output,'energy36-donor');command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*map(str,objects.values()),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copy2(kernel,output/kernel.name);publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 meta.update(status='NEW_RESOLVED_PHASE_SOIL_CONTACT_APPLICATION_LINKED_NOT_MODEL_QUALIFIED',actual_donor_flags=donor,new_owner_flags=flags,objects={n:H(p.read_bytes()) for n,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()),compiler_executions=len(commands),production_model_executions=0,commands=commands)
 assert len(meta['objects'])==91 and len(commands)==9
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions','production_model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','contact','provider','emission','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();build(a.previous,a.contact,a.provider,a.emission,a.case,a.output,a.opt)
