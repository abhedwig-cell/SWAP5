"""Literal, observed and corrected real B1 callbacks at one native host/opt."""
import argparse,json,os,pathlib,shutil,struct,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from app.soil_energy105 import private_source,bridge_source,backend
from app.soil_energy08.original_project import SOURCE_PATHS
from tests.nomacro_science105.driver_source import render as driver
H=private_source.H
PUBLIC_FILES=['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','REFUSAL_PHYSICAL_BEFORE.bin','REFUSAL_PHYSICAL_AFTER.bin','REFUSAL_INPUT_BEFORE.bin','REFUSAL_INPUT_AFTER.bin','UNWRAPPED_ORIGINAL_MUTATED.bin','RETRY_STATE.bin','energy08-trace.txt','energy10-boundary.txt','REFUSAL.txt']

def main(provider,out,opt):
 assert out.is_dir() and not any(out.iterdir())
 actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 provider=provider.resolve();fc=pathlib.Path(shutil.which('gfortran')).resolve();prepared=json.loads((provider/'PREPARED.json').read_bytes())
 assert H(fc.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 assert prepared['floating_point_profile']['id']=='gnu-x86_64-separate-ops-v1'
 legacy=provider/'build/swap-obj';tt=provider/'build/ttutil-obj';flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
 r=dict(status='BEFORE_CALLBACK105',actual_source=actor,optimization=opt,legacy_flags=backend.LEGACY_FLAGS,modern_flags=flags,compiler_sha256=H(fc.read_bytes()),provider_PREPARED_sha256=H((provider/'PREPARED.json').read_bytes()),commands=[],actual_compile_calls=0,actual_link_calls=0,actual_thermal_driver_processes=0,original_hydrological_model_processes=0,full_original_model_periods_reexecuted=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',all_private_water_crop_rollback_qualified=False,contexts={})
 def save():(out/'CALLBACK105.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(argv,cwd,label,kind,env=None):
  event=dict(argv=list(map(str,argv)),cwd=str(cwd),kind=kind,status='BEFORE_CHILD');r['commands'].append(event);r[kind]+=1;save()
  q=subprocess.run(event['argv'],cwd=cwd,env=env,capture_output=True,timeout=60)
  for field in ['stdout','stderr']:
   b=getattr(q,field);p=cwd/(label+'.'+field);p.write_bytes(b);event[field]=dict(path=p.relative_to(out).as_posix(),sha256=H(b),bytes=len(b))
  event.update(status='CHILD_RETURNED',returncode=q.returncode);save()
  if q.returncode:raise RuntimeError(label+': '+q.stdout.decode(errors='replace')[-1000:]+'\n'+q.stderr.decode(errors='replace')[-2400:])
  return q
 save()
 try:
  literal=out/'literal';observed=out/'observed';modern=out/'modern';caller=out/'caller';fixed=out/'fixed'
  for p in [literal,observed,modern,caller,fixed]:p.mkdir()
  raw=private_source.original();variant,inverse=private_source.render();bridge,bridge_inverse=bridge_source.render();probe,driver_inverse=driver()
  r.update(B1_source_inverse=inverse,bridge_source_inverse=bridge_inverse,driver_source_inverse=driver_inverse)
  for folder,body in [(literal,raw),(observed,variant)]:
   p=folder/'temperature.f90';p.write_bytes(body)
   execute([fc,*backend.LEGACY_FLAGS,'-I',legacy,'-I',tt,'-J',folder,'-c',p,'-o',folder/'temperature.o'],folder,'compile','actual_compile_calls')
  for path in SOURCE_PATHS:
   execute([fc,*flags,'-I',modern,'-I',literal,'-I',legacy,'-I',tt,'-J',modern,'-c',R/path,'-o',modern/(pathlib.Path(path).stem+'.o')],modern,pathlib.Path(path).stem,'actual_compile_calls')
  p=fixed/'selected_private_temperature.f90';p.write_bytes(bridge)
  execute([fc,*flags,'-I',observed,'-I',modern,'-I',legacy,'-I',tt,'-J',fixed,'-c',p,'-o',fixed/'original_temperature.o'],fixed,'compile','actual_compile_calls')
  p=caller/'driver.f90';p.write_bytes(probe)
  stub=caller/'unused_parent.f90';stub.write_text("subroutine unused_parent105(t)bind(C,name='energy14_parent_entry')\nuse iso_c_binding,only:c_int\ninteger(c_int),intent(in)::t\nerror stop 'private105 unselected parent entry invoked'\nend subroutine\n")
  execute([fc,*flags,'-c',stub,'-o',caller/'unused_parent.o'],caller,'stub','actual_compile_calls')
  for name,defs,modpath in [('old',[],literal),('private',['-DPRIVATE105'],observed)]:
   execute([fc,*flags,'-cpp',*defs,'-I',modpath,'-I',modern,'-I',legacy,'-J',caller,'-c',p,'-o',caller/(name+'.o')],caller,'compile-'+name,'actual_compile_calls')
  objects=sorted(legacy.glob('*.o'));nm=fc.with_name('nm.exe' if os.name=='nt' else 'nm')
  symbols=subprocess.run([str(nm),'-g','--defined-only',*map(str,objects)],capture_output=True,check=True,timeout=30);(out/'ORIGINAL_PROVIDER_GLOBAL_SYMBOLS105.txt').write_bytes(symbols.stdout)
  current=None;excluded=[]
  for line in symbols.stdout.decode(errors='replace').splitlines():
   if line.endswith(':'):current=line[:-1]
   if current and line.split() and line.split()[-1] in ['MAIN__','main','_main']:excluded.append(pathlib.Path(current).name)
  excluded=sorted(set(excluded));assert len(excluded)<=2
  objects=[p for p in objects if p.name!='temperature.o' and p.name not in excluded]
  r.update(excluded_original_main_objects=excluded,unchanged_legacy_objects_sha256={p.name:H(p.read_bytes()) for p in objects},unchanged_archive_provider_temperature_sha256=H((legacy/'temperature.o').read_bytes()))
  modern_objects=[modern/(pathlib.Path(p).stem+'.o') for p in SOURCE_PATHS]
  cfg=out/'forcing.dat';cfg.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n0\n20 12 15 10 14 8\n18 12\n')
  env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(cfg),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
  for name,main,thermal,corrected in [('literal-original','old',literal,False),('old-compiled-caller-observed','old',observed,False),('private-observed','private',observed,False),('private-corrected','private',observed,True)]:
   folder=out/name;folder.mkdir();exe=folder/('callback.exe' if os.name=='nt' else 'callback');selected=[fixed/'original_temperature.o' if corrected and p.name=='original_temperature.o' else p for p in modern_objects]
   execute([fc,*flags,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',caller/(main+'.o'),caller/'unused_parent.o',*selected,thermal/'temperature.o',*objects,tt/'libttutil.a','-o',exe],folder,'link','actual_link_calls')
   for label in ['water-imbalance','cold-post-solve']:
    d=folder/label;d.mkdir();execute([exe,'checked','3','1',label],d,'run','actual_thermal_driver_processes',env)
  for label in ['water-imbalance','cold-post-solve']:
   base=out/'literal-original'/label;checks={}
   for name in ['old-compiled-caller-observed','private-observed','private-corrected']:
    checks[name]={}
    for file in PUBLIC_FILES:
     body=(base/file).read_bytes();assert (out/name/label/file).read_bytes()==body,(name,label,file)
     checks[name][file]=H(body)
   def read(name,file):return (out/name/label/('PRIVATE105_'+file+'.bin')).read_bytes()
   before=read('private-observed','BEFORE');after=read('private-observed','AFTER_REFUSAL');direct=read('private-observed','DIRECT');retry=read('private-observed','RETRY')
   assert direct==retry and before!=after
   fixed_before=read('private-corrected','BEFORE');fixed_after=read('private-corrected','AFTER_REFUSAL')
   assert fixed_before==fixed_after and read('private-corrected','DIRECT')==read('private-corrected','RETRY')
   r['contexts'][label]=dict(public_results_inputs_traces_exact_to_literal_original=checks,original_private_snapshot_changed_bytes=sum(a!=b for a,b in zip(before,after)),original_private_payload_changed_bytes=sum(a!=b for a,b in zip(before[104:],after[104:])),original_private_direct_retry_exact=True,corrected_private_snapshot_bytes=len(fixed_before),corrected_private_payload_bytes=len(fixed_before)-104,corrected_private_changed_bytes_after_refusal=0,corrected_private_direct_retry_exact=True,snapshot_import_corruption_controls=2,private_header=list(struct.unpack_from('<13q',fixed_before)),expected_real_refusal_status=2 if label=='water-imbalance' else 6)
   save()
  r.update(status='CALLBACK105_LITERAL_PRESERVATION_WARM_PRIVATE_WITNESS_AND_INTERNAL_RESTORE_DIRECT_RETRY_PASS',qualified_scope='Current native host/compiler: legacy numeric B1 O2, modern '+opt+', four accepted callbacks, early water refusal and late real post-solve negative-liquid refusal; same-process private persistent workspace only',original_provider_unmodified=H((legacy/'temperature.o').read_bytes())==r['unchanged_archive_provider_temperature_sha256'])
  assert r['original_provider_unmodified'] and r['actual_thermal_driver_processes']==8 and r['actual_compile_calls']==20 and r['actual_link_calls']==4
  save();print(json.dumps({k:r[k] for k in ['status','optimization','actual_compile_calls','actual_link_calls','actual_thermal_driver_processes','qualified_scope']}))
 except BaseException as e:
  r.update(status='CALLBACK105_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==actor and not subprocess.check_output(['git','status','--porcelain'],cwd=R)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--provider',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.provider,a.output.resolve(),a.opt)
