"""Reuse actual unchanged numerical objects; compile new runtime and four callers."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy50.source import check,git
from tests.nomacro_energy49.build_application import retained_source_blobs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,owned,provider,prepared,output,opt):
 scope=check();old=json.loads((previous/'BUILD.json').read_bytes());om=json.loads((owned/'BUILD.json').read_bytes());prep=json.loads((prepared/'PREPARED50.json').read_bytes())
 compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());assert pin==old['compiler_sha256']==om['compiler_sha256']and old['optimization']==om['optimization']==opt
 assert H((provider/'PREPARED.json').read_bytes())==old['generation_provider_prepared_sha256']
 before=retained_source_blobs(old['actual_source'],old['runtime_sources']);runtime_sources={};newline_only={}
 for p,sha in old['runtime_sources'].items():
  b=before[p];assert sha in[H(b),H(b.replace(b'\n',b'\r\n'))];current=(ROOT/p).read_bytes();assert N(current)==b,('Changed original application runtime',p);runtime_sources[p]=H(current)
  if H(current)!=sha:newline_only[p]=dict(original_sha256=sha,current_sha256=H(current),canonical_blob_sha256=H(b),normalized_body_literal=True)
 assert dict(inputs.inventory(prepared/'case'))==prep['input_inventory'];output.mkdir(exist_ok=False)
 mods={};objects={};reused={};owned_mods={'mod_phase_storage_owner50.mod','mod_phase_storage50_codec.mod','mod_phase_cache50_codec.mod','mod_persistent_phase_soil50.mod','mod_owner_words48.mod','mod_open_phase43_observer.mod','mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_soil_energy08_packet.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod','mod_bare_surface_energy15.mod','mod_bare_atmosphere_soil45.mod','mod_actual_water_thermal47.mod','mod_actual_water_thermal47_codec.mod'}
 for folder in [previous,owned]:
  for p in folder.glob('*.mod'):
   if folder==owned and p.name not in owned_mods:continue
   b=p.read_bytes();target=output/p.name
   if target.exists():assert target.read_bytes()==b,('Incompatible actual retained interface',p.name)
   else:target.write_bytes(b)
   mods[p.name]=H(b)
 excluded={'runtime49.o','macropore.o','swap.o','swap_main.o','original_temperature49.o','terminal49.o','owner49.o','phase_codec49.o','codec49.o'}
 assert excluded<=set(old['objects'])and len(old['objects'])==101
 for name,pin_ in old['objects'].items():
  b=(previous/name).read_bytes();assert H(b)==pin_
  if name in excluded:continue
  target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=pin_,actual_retained_container_source=old['actual_source'],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_product_record=old['reused_objects'].get(name))
 for name,unit in [('persistent50.o','src/process/mod_persistent_phase_soil50.f90'),('owner50.o','app/soil_energy50/owner.f90'),('phase_codec50.o','app/soil_energy50/phase_codec.f90'),('codec50.o','app/soil_energy50/codec.f90')]:
  b=(owned/name).read_bytes();assert H(b)==om['objects'][name]and git('cat-file','blob',om['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit);target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=H(b),unit=unit,actual_retained_container_source=om['actual_source'],original_BUILD_sha256=H((owned/'BUILD.json').read_bytes()),original_product_record=om.get('original_owner_BUILD',{}))
 for name,pin_ in prep['generated'].items():
  b=(prepared/'emitted'/name).read_bytes();assert H(b)==pin_;(output/name).write_bytes(b)
 shutil.copytree(prepared/'case',output/'producer-case')
 sources=['app/soil_energy50/'+n for n in ['runtime.f90','owner.f90','phase_codec.f90','codec.f90']]+['src/process/mod_persistent_phase_soil50.f90']+['tests/nomacro_energy50/'+n for n in ['build_application.py','prepare_application.py','CONTRACT_PROSPECTIVE_V1.json','OWNED_STORAGE_CONTRACT_V1.json','ORIGINAL_RUNTIME_CONTRACT_PROSPECTIVE_V1.json','ORIGINAL_RUNTIME_CONTROL_AMENDMENT_V2.json']]
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];donor=[('-'+opt)if f in ['-O0','-O2']else f for f in old['actual_donor_flags']]
 meta=dict(status='BEFORE_PERSISTENT_PHASE_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,retained_water_optimization=old['optimization'],retained_numeric_optimization=old.get('retained_numeric_optimization'),sources={s:H((ROOT/s).read_bytes())for s in sources},input_inventory=prep['input_inventory'],prepared50=prep,generated={n:H((output/n).read_bytes())for n in prep['generated']},retained_interfaces=dict(mods),reused_objects=reused,original_BUILD=old,original_owned_BUILD=om,restart_publisher=old['restart_publisher'],runtime_sources=runtime_sources,original_runtime_newline_only_variants=newline_only,generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),generation_provider_path=str(provider.resolve()),new_owner_flags=flags,actual_donor_flags=donor,old_numerical_bodies_recompiled=False,original_B1_body_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[];produced_mods={}
 def invoke(args,label):
  argv=list(map(str,args));prior={p.name:H(p.read_bytes())for p in output.glob('*.mod')};q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  changed={p.name:H(p.read_bytes())for p in output.glob('*.mod')if prior.get(p.name)!=H(p.read_bytes())}
  for name,sha in changed.items():produced_mods[name]=dict(sha256=sha,actual_compilation_source=scope['actual_source'],unit=label,previous_actual_interface_sha256=prior.get(name));meta['retained_interfaces'].pop(name,None)
  calls.append(dict(argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),actual_produced_or_changed_interfaces=changed));meta.update(status='PERSISTENT_PHASE_APPLICATION_BUILD_PROGRESS'if q.returncode==0 else'PERSISTENT_PHASE_APPLICATION_BUILD_REFUSAL_NOT_QUALIFIED',actual_produced_interfaces=produced_mods,invocations=calls,compiler_executions=len(calls));(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+chr(10));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 target=output/'runtime50.o';invoke([compiler,*flags,*inc,'-c',ROOT/'app/soil_energy50/runtime.f90','-o',target],'runtime50');objects[target.name]=target
 for name in ['macropore.f90','swap.f90','swap_main.f90','original_temperature50.f90']:
  target=output/(pathlib.Path(name).stem+'.o');invoke([compiler,*donor,*inc,'-c',output/name,'-o',target],target.stem);objects[target.name]=target
 exe=host.executable(output,'energy50-donor');invoke([compiler,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects.values(),provider/'build/ttutil-obj/libttutil.a'],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copyfile(kernel,output/kernel.name)
 if sys.platform!='win32':(output/kernel.name).chmod((output/kernel.name).stat().st_mode|0o111)
 publisher=previous/('restart_publish.dll'if sys.platform=='win32'else'restart_publish.so');shutil.copyfile(publisher,output/publisher.name);assert H(kernel.read_bytes())==old['kernel_sha256']
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];assert len(objects)==101 and len(calls)==6
 meta.update(status='NEW_PERSISTENT_PHASE_ORIGINAL_WATER_LINKED_NOT_MODEL_QUALIFIED',objects={name:H(p.read_bytes())for name,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','owned','provider','prepared','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.owned,a.provider,a.prepared,a.output,a.opt)
