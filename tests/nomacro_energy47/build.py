"""Reuse actual original-water provider and tested heat owner/codec products."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy47.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,heat,numeric,provider,emission,case,output,opt,partial=None):
 scope=check();old=json.loads((previous/'BUILD.json').read_bytes());hb=json.loads((heat/'BUILD.json').read_bytes());nb=json.loads((numeric/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==old['compiler_sha256']==hb['compiler_sha256']==nb['compiler_sha256'];assert len(old['objects'])==93 and hb['optimization']==opt
 for p,sha in old['runtime_sources'].items():assert H((ROOT/p).read_bytes())==sha,p
 assert H((provider/'PREPARED.json').read_bytes())==old['generation_provider_prepared_sha256']
 emitted=json.loads((emission/'EMITTED47.json').read_bytes());assert emitted['input_inventory']==dict(inputs.inventory(case));assert emitted['compiler_executions']==emitted['model_executions']==0;output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name in ['mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_soil_energy08_packet.mod','mod_bare_surface_energy15.mod','mod_atmosphere_phase_soil39.mod']:assert (previous/name).read_bytes()==(heat/name).read_bytes()
 for p in heat.glob('*.mod'):shutil.copyfile(p,output/p.name)
 excluded={'runtime.o','observer.o','swap.o','swap_main.o','macropore.o','original_temperature43.o','mod_linear_mixture_sensible_storage.o','mod_reference_linear_solver.o','mod_soil_energy08.o','packet.o','mod_bare_surface_energy15.o'};assert excluded<=set(old['objects']);objects={};reused={}
 for name,sha in old['objects'].items():
  b=(previous/name).read_bytes();assert H(b)==sha
  if name in excluded:continue
  (output/name).write_bytes(b);objects[name]=output/name;reused[name]=dict(sha256=sha,actual_retained_B43_copy_source=old['actual_source'],actual_retained_B43_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),actual_original_metadata=old['reused_objects'].get(name))
 assert len(objects)==82
 mapping=['mod_linear_mixture_sensible_storage.o','mod_reference_linear_solver.o','mod_soil_energy08.o','packet.o','mod_bare_surface_energy15.o','bare_atmosphere45.o']
 for i,name in enumerate(mapping):
  oldname=str(i)+'.o';b=(heat/oldname).read_bytes();assert H(b)==hb['retained_objects'][oldname]==nb['objects'][oldname];meta=nb['reused_objects'][oldname];assert git('cat-file','blob',meta['original_actual_compilation_source']+':'+meta['unit'])==git('cat-file','blob','HEAD:'+meta['unit']);(output/name).write_bytes(b);objects[name]=output/name;reused[name]=dict(sha256=H(b),actual_original_compilation_metadata=meta,numeric_product_BUILD_sha256=H((numeric/'BUILD.json').read_bytes()),numeric_product_actual_source=nb['actual_source'],actual_codec_BUILD_sha256=H((heat/'BUILD.json').read_bytes()))
 for name,unit,actor in [('owner47.o','app/soil_energy47/owner.f90',hb['actual_owner_compilation_source']),('codec47.o','app/soil_energy47/codec.f90',hb['actual_source'])]:
  b=(heat/name).read_bytes();assert H(b)==hb['objects'][name] and git('cat-file','blob',actor+':'+unit)==git('cat-file','blob','HEAD:'+unit);(output/name).write_bytes(b);objects[name]=output/name;reused[name]=dict(sha256=H(b),actual_original_compilation_source=actor,unit=unit,actual_codec_BUILD_sha256=H((heat/'BUILD.json').read_bytes()))
 assert len(objects)==90
 changed=[]
 for p in emission.glob('*.f90'):
  b=p.read_bytes();assert H(N(b))==emitted['generated_closure'][p.name];(output/p.name).write_bytes(b);prior=previous/p.name.replace('original_temperature47','original_temperature43')
  if not prior.is_file() or N(prior.read_bytes())!=N(b):changed.append(p.name)
 assert set(changed)=={'swap.f90','swap_main.f90','macropore.f90','original_temperature47.f90'}
 shutil.copytree(case,output/'producer-case');sources=['app/soil_energy47/runtime.f90','app/soil_energy47/owner.f90','app/soil_energy47/codec.f90',*[f'tests/nomacro_energy47/{n}' for n in ['build.py','emit.py','prepare.py','application.py','CONTRACT_PROSPECTIVE_V1.json','OWNERSHIP_CONTRACT_V1.md','NATIVE_CODEC_CONTRACT_V1.md']]]
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];donor=[('-'+opt) if f in ['-O0','-O2'] else f for f in old['actual_donor_flags']]
 if partial is not None:
  pm=json.loads((partial/'BEFORE_COMPILE.json').read_bytes());commands=json.loads((partial/'INVOCATIONS.json').read_bytes());assert pm['compiler_sha256']==pin and pm['optimization']==opt
  call=next(c for c in commands if c['returncode']==0 and '-c' in c['argv'] and c['argv'][c['argv'].index('-c')+1].replace('\\','/').endswith('/macropore.f90'))
  assert H((partial/'macropore.f90').read_bytes())==pm['generated']['macropore.f90']==H((output/'macropore.f90').read_bytes())
  text=(output/'macropore.f90').read_text();assert 'use mod_warm_bare_energy47,only:native47,precheck_native47' in text
  prior_runtime=git('cat-file','blob',pm['actual_source']+':app/soil_energy47/runtime.f90').decode();current_runtime=N((ROOT/'app/soil_energy47/runtime.f90').read_bytes()).decode()
  for name in ['native47','precheck_native47']:
   marker=' subroutine '+name+'(';a=prior_runtime[prior_runtime.index(marker):];a=a[:a.index(' end subroutine')+len(' end subroutine')];b=current_runtime[current_runtime.index(marker):];b=b[:b.index(' end subroutine')+len(' end subroutine')];assert a==b
  b=(partial/'macropore.o').read_bytes();(output/'macropore.o').write_bytes(b);objects['macropore.o']=output/'macropore.o';reused['macropore.o']=dict(sha256=H(b),actual_original_compilation_source=pm['actual_source'],unit='generated/macropore.f90',actual_original_invocation=call,actual_original_preflight_sha256=H((partial/'BEFORE_COMPILE.json').read_bytes()),relevant_native47_and_precheck_interfaces_literal=True,unused_pending_probe_kind_not_a_dependency=True)
 meta=dict(status='BEFORE_NEW_ACTUAL_WATER_WARM_BARE_COMPILE',actual_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,changed_owner_optimization=opt,retained_water_optimization=old['optimization'],retained_numeric_optimization=nb.get('numeric_baseline_optimization',nb['optimization']),changed_E45_optimization=nb['optimization'],whole_old_closure_O2_not_inferred=opt!=old['optimization'] or opt!=nb.get('numeric_baseline_optimization',nb['optimization']),sources={p:H((ROOT/p).read_bytes()) for p in sources},input_inventory=dict(inputs.inventory(case)),generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},generated_normalized_closure=emitted['generated_closure'],original_B43_actual_source=old['actual_source'],original_B43_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_heat_codec_BUILD_sha256=H((heat/'BUILD.json').read_bytes()),numeric_product_BUILD_sha256=H((numeric/'BUILD.json').read_bytes()),numeric_product_actual_source=nb['actual_source'],reused_objects=reused,restart_publisher=old['restart_publisher'],runtime_sources=old['runtime_sources'],generation_provider_path=str(provider.resolve()),generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),new_owner_flags=flags,actual_donor_flags=donor,old_numerical_bodies_recompiled=False,original_B1_body_recompiled=False,old_original_periods_executed=0,new_actual_water_application_executions=0,whole_SWAP_energy_qualified=False);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 def invoke(cmd,label):
  cmd=list(map(str,cmd));p=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);calls.append(dict(argv=cmd,returncode=p.returncode));(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 invoke([compiler,*flags,*inc,'-c',ROOT/'app/soil_energy47/runtime.f90','-o',output/'runtime47.o'],'runtime47');objects['runtime47.o']=output/'runtime47.o'
 for name in ['macropore.f90','swap.f90','swap_main.f90','original_temperature47.f90']:
  if partial is not None and name=='macropore.f90':continue
  obj=pathlib.Path(name).stem+'.o';invoke([compiler,*donor,*inc,'-c',output/name,'-o',output/obj],pathlib.Path(name).stem);objects[obj]=output/obj
 exe=host.executable(output,'energy47-donor');invoke([compiler,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects.values(),provider/'build/ttutil-obj/libttutil.a'],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copyfile(kernel,output/kernel.name)
 if sys.platform!='win32':(output/kernel.name).chmod((output/kernel.name).stat().st_mode|0o111)
 publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name);assert H(kernel.read_bytes())==old['kernel_sha256']
 meta.update(status='NEW_ACTUAL_WATER_WARM_BARE_LINKED_NOT_MODEL_QUALIFIED',objects={name:H(p.read_bytes()) for name,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()),compiler_executions=len(calls),invocations=calls);assert len(objects)==95 and len(calls)==(5 if partial is not None else 6);(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions','new_actual_water_application_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','heat','numeric','provider','emission','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');p.add_argument('--partial',type=pathlib.Path);a=p.parse_args();build(a.previous.resolve(),a.heat.resolve(),a.numeric.resolve(),a.provider.resolve(),a.emission.resolve(),a.case.resolve(),a.output.resolve(),a.opt,a.partial.resolve() if a.partial else None)
