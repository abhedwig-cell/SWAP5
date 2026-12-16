"""Compile only native V2 runtime and four callers from actual retained E47 products."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def retained_source_blobs(actor,names):
 names=list(names);request=''.join(actor+':'+name+'\n'for name in names).encode();q=subprocess.run(['git','cat-file','--batch'],input=request,cwd=ROOT,capture_output=True,check=True);at=0;result={}
 for name in names:
  end=q.stdout.index(b'\n',at);header=q.stdout[at:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);at=end+1;result[name]=q.stdout[at:at+size];at+=size;assert q.stdout[at:at+1]==b'\n';at+=1
 assert at==len(q.stdout);return result
def build(previous,owned,provider,prepared,output,opt):
 scope=check();old=json.loads((previous/'BUILD.json').read_bytes());om=json.loads((owned/'BUILD.json').read_bytes());prep=json.loads((prepared/'PREPARED50V2.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
 assert pin==old['compiler_sha256']==om['compiler_sha256'] and old['optimization']==om['optimization']==opt
 assert H((provider/'PREPARED.json').read_bytes())==old['generation_provider_prepared_sha256']
 # RC1 subsequently admitted only a source-identity seam in two public build
 # helpers. These helpers are not the retained numerical products. Verify the
 # literal pre/post transformations instead of relabelling their old hashes.
 old_runtime=retained_source_blobs(old['actual_source'],old['runtime_sources']);changed=set();newline_only={}
 for p,sha in old['runtime_sources'].items():
  original=old_runtime[p];assert sha in[H(original),H(original.replace(b'\n',b'\r\n'))]
  current=(ROOT/p).read_bytes()
  if N(current)!=original:changed.add(p)
  elif H(current)!=sha:newline_only[p]=dict(original_retained_sha256=sha,actual_current_sha256=H(current),canonical_source_sha256=H(original),complete_normalized_source_literal=True)
 assert changed=={'app/hybrid_water/fortran_build.py','app/hybrid_water/macro_project.py'}
 seams={}
 for p in changed:
  original=old_runtime[p]
  expected=original.decode();rows=expected.splitlines(keepends=True);rows.insert(1,'from source_identity import source_commit\n');expected=''.join(rows)
  if p.endswith('fortran_build.py'):
   before="source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,env=env).decode().strip()";after='source_head=source_commit(ROOT)';assert expected.count(before)==1;expected=expected.replace(before,after)
  else:
   for before,after in [("('macro_project.py','native_inventory.py'","('macro_project.py','source_identity.py','native_inventory.py'"),("host_source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()","host_source_head=source_commit(ROOT)")]:assert expected.count(before)==1;expected=expected.replace(before,after)
  assert expected.encode()==N((ROOT/p).read_bytes()),('Unreviewed source seam',p)
  seams[p]=dict(original_source=old['actual_source'],original_blob_sha256=H(original),actual_current_sha256=H((ROOT/p).read_bytes()),exact_source_identity_only_transform=True,numerical_body_changed=False,build_helper_executed=False)
 runtime_sources={p:H((ROOT/p).read_bytes())for p in old['runtime_sources']};runtime_sources['app/hybrid_water/source_identity.py']=H((ROOT/'app/hybrid_water/source_identity.py').read_bytes())
 assert dict(inputs.inventory(prepared/'case'))==prep['input_inventory'];output.mkdir(exist_ok=False);mods={};objects={};reused={}
 for folder in [previous,owned]:
  for p in folder.glob('*.mod'):
   if folder==owned and p.name not in {
    'mod_phase_storage50_v2_owner.mod','mod_phase_storage50_v2_codec.mod','mod_phase_cache50_codec.mod',
    'mod_persistent_phase_soil50.mod','mod_owner_words48.mod','mod_open_phase43_observer.mod',
    'mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod',
    'mod_soil_energy08_packet.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod',
    'mod_atmosphere_phase_soil39.mod','mod_bare_surface_energy15.mod','mod_bare_atmosphere_soil45.mod',
    'mod_actual_water_thermal47.mod','mod_actual_water_thermal47_codec.mod'}:continue
   b=p.read_bytes();target=output/p.name
   if target.exists():assert target.read_bytes()==b,('Incompatible retained module',p.name)
   else:target.write_bytes(b)
   mods[p.name]=H(b)
 excluded={'runtime47.o','macropore.o','swap.o','swap_main.o','original_temperature47.o'};assert excluded<=set(old['objects']) and len(old['objects'])==95
 for name,pin_ in old['objects'].items():
  b=(previous/name).read_bytes();assert H(b)==pin_
  if name in excluded:continue
  target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=pin_,actual_container_source=old['actual_source'],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_product_record=old['reused_objects'].get(name))
 for name,unit in [('persistent50.o','src/process/mod_persistent_phase_soil50.f90'),('owner50v2.o','app/soil_energy50/owner_v2.f90'),('phase_codec50.o','app/soil_energy50/phase_codec.f90'),('codec50v2.o','app/soil_energy50/codec_v2.f90'),('words48.o','app/soil_energy48/words.f90'),('observer.o','tests/nomacro_energy43/observer.f90')]:
  b=(owned/name).read_bytes();assert H(b)==om['objects'][name] and git('cat-file','blob',om['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit);target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=H(b),unit=unit,actual_container_source=om['actual_source'],original_BUILD_sha256=H((owned/'BUILD.json').read_bytes()),original_product_record=om.get('original_owner_BUILD',{}))
 for name,pin_ in prep['generated'].items():
  b=(prepared/'emitted'/name).read_bytes();assert H(b)==pin_;(output/name).write_bytes(b)
 shutil.copytree(prepared/'case',output/'producer-case');sources=['app/soil_energy50/runtime_v2.f90','app/soil_energy50/owner_v2.f90','app/soil_energy50/codec_v2.f90','app/soil_energy50/phase_codec.f90','src/process/mod_persistent_phase_soil50.f90','tests/nomacro_energy50/build_native_application.py','tests/nomacro_energy50/prepare_native_application.py','tests/nomacro_energy50/CONTRACT_PROSPECTIVE_V1.json','tests/nomacro_energy50/CONSERVATIVE_PRIMARY_MASS_V2_CONTRACT.json']
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];donor=[('-'+opt)if f in ['-O0','-O2']else f for f in old['actual_donor_flags']]
 meta=dict(status='BEFORE_PRIMARY_PHASE_MASS_V2_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,retained_water_optimization=old['optimization'],retained_numeric_optimization=old.get('retained_numeric_optimization'),sources={s:H((ROOT/s).read_bytes())for s in sources},input_inventory=prep['input_inventory'],prepared50_v2=prep,generated={n:H((output/n).read_bytes())for n in prep['generated']},retained_interfaces=mods,reused_objects=reused,original_BUILD=old,original_owned_BUILD=om,restart_publisher=old['restart_publisher'],runtime_sources=runtime_sources,original_runtime_source_identity_seams=seams,generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),generation_provider_path=str(provider.resolve()),new_owner_flags=flags,actual_donor_flags=donor,old_numerical_bodies_recompiled=False,original_B1_body_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 meta['original_runtime_newline_only_variants']=newline_only
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 def invoke(argv,label):
  argv=list(map(str,argv));q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);calls.append(dict(argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));meta.update(status='PRIMARY_PHASE_MASS_V2_NATIVE_APPLICATION_BUILD_PROGRESS'if q.returncode==0 else'PRIMARY_PHASE_MASS_V2_NATIVE_APPLICATION_BUILD_REFUSAL_NOT_QUALIFIED',invocations=calls,compiler_executions=len(calls));(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 target=output/'runtime50v2.o';invoke([compiler,*flags,*inc,'-c',ROOT/'app/soil_energy50/runtime_v2.f90','-o',target],'runtime50v2');objects[target.name]=target
 for name in ['macropore.f90','swap.f90','swap_main.f90','original_temperature50v2.f90']:
  target=output/(pathlib.Path(name).stem+'.o');invoke([compiler,*donor,*inc,'-c',output/name,'-o',target],target.stem);objects[target.name]=target
 exe=host.executable(output,'energy50v2-donor');invoke([compiler,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects.values(),provider/'build/ttutil-obj/libttutil.a'],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copyfile(kernel,output/kernel.name)
 if sys.platform!='win32':(output/kernel.name).chmod((output/kernel.name).stat().st_mode|0o111)
 publisher=previous/('restart_publish.dll'if sys.platform=='win32'else'restart_publish.so');shutil.copyfile(publisher,output/publisher.name);assert H(kernel.read_bytes())==old['kernel_sha256']
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];assert len(objects)==101 and len(calls)==6
 meta.update(status='NEW_PRIMARY_PHASE_MASS_V2_NATIVE_ORIGINAL_WATER_LINKED_NOT_MODEL_QUALIFIED',objects={name:H(p.read_bytes())for name,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','owned','provider','prepared','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.owned,a.provider,a.prepared,a.output,a.opt)
