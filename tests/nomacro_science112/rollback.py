"""Actual public E26 objects, old compiled caller and opaque private rollback."""
import argparse,json,os,pathlib,re,shutil,struct,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science112.driver_source import render
from tests.nomacro_science108.driver_source import render as old_driver
from tests.nomacro_science107.callback import PUBLIC
from app.soil_energy24.original_project import SOURCE_PATHS
from app.soil_energy112.backend import validate
from app.soil_energy24.render_original import transform
from app.soil_energy112.bridge_source import render as selected_bridge

def main(build,provider,out,native_cache=None):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');a=json.loads((build/'literal/BUILD.json').read_bytes());b=json.loads((build/'selected/BUILD.json').read_bytes());assert a['sources']==b['sources'] and a['compiler_sha256']==b['compiler_sha256'];validate(build/'selected',b['private_B1_rollback']);fc=pathlib.Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==b['compiler_sha256'];opt=b['optimization'];flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];legacy=provider/'swap-obj';tt=provider/'ttutil-obj'
 r=dict(status='BEFORE_CURRENT_PUBLIC112_N34_PRIVATE_AND_COMPLETE_EXPORT_OWNER_ROLLBACK',actual_source=actor,actual_public_bundle_sources={k:v['actual_source'] for k,v in [('literal',a),('selected',b)]},actual_public_BUILD_sha256={k:H((build/k/'BUILD.json').read_bytes()) for k in ['literal','selected']},optimization=opt,compiler_sha256=H(fc.read_bytes()),neutral_caller_compiles=0,observer_bridge_compiles=0,actual_links=0,thermal_driver_processes=0,production_component_compiles=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',events=[],contexts={},pending_contexts={},cross_process_private_heap_equality_claimed=False)
 def save():(out/'ROLLBACK112.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(argv,cwd,label,kind,env=None):
  event=dict(argv=list(map(str,argv)),cwd=str(cwd),kind=kind,status='BEFORE_CHILD',executable_sha256=H(pathlib.Path(argv[0]).read_bytes()),input_object_sha256={str(p):H(p.read_bytes()) for value in argv for p in [pathlib.Path(value)] if p.suffix in ['.o','.a'] and p.is_file()});r['events'].append(event);r[kind]+=1;save();q=subprocess.run(event['argv'],cwd=cwd,capture_output=True,env=env,timeout=60)
  for field in ['stdout','stderr']:raw=getattr(q,field);p=cwd/(label+'.'+field);p.write_bytes(raw);event[field]=dict(path=p.relative_to(out).as_posix(),bytes=len(raw),sha256=H(raw))
  event.update(returncode=q.returncode,status='CHILD_RETURNED');save()
  if q.returncode:raise RuntimeError(label+': '+q.stdout.decode(errors='replace')[-1000:]+'\n'+q.stderr.decode(errors='replace')[-2400:])
 save()
 try:
  if native_cache is None:
   pin=json.loads((R/'integration/nomacro-science108/CURRENT_CUSTODY_V1.json').read_bytes())['local108'];old=RetainedArchive(pin);prefix='audit/rollback-'+opt+'-v1/';read=lambda name:old.read(prefix+name);logical=prefix+'old.o'
  else:
   prepared=json.loads((native_cache/'PREPARED112.json').read_bytes());host=prepared['native_survey'];pin=host['pins']['native108_host'];read=lambda name:(native_cache/'oldcallers'/opt/name).read_bytes();logical=opt+'/rollback/old.o';assert H(read('old.o'))==host['contexts'][opt]['old_compiled_caller_sha256']
  original_report=json.loads(read('ROLLBACK108.json'));assert original_report['compiler_sha256']==b['compiler_sha256'] and original_report['optimization']==opt
  original_body=read('driver.f90');assert original_body==old_driver()[0];old_object=read('old.o');(out/'original108-old.o').write_bytes(old_object);r['actual_old_compiled_caller']=dict(custody=pin,logical=logical,sha256=H(old_object),compiler_sha256=original_report['compiler_sha256'],original_actual_source=original_report['actual_source'],original_driver_sha256=H(original_body),actual_old_object_reused_without_recompilation=True);save()
  body,inverse=render();caller=out/'driver112.f90';caller.write_bytes(body);r['driver_inverse']=inverse;save()
  for name,defs,route in [('extended',[],'literal'),('private',['-DPRIVATE105'],'selected')]:execute([fc,*flags,'-cpp',*defs,'-I',build/route,'-I',legacy,'-I',tt,'-J',out,'-c',caller,'-o',out/(name+'.o')],out,'caller-'+name,'neutral_caller_compiles')
  original=sorted(legacy.glob('*.o'));nm=fc.with_name('nm.exe' if os.name=='nt' else 'nm');q=subprocess.run([nm,'-A','--defined-only',*map(str,original)],capture_output=True,check=True,timeout=30);(out/'PROVIDER_SYMBOLS112.txt').write_bytes(q.stdout);mains={line.rsplit(':',1)[0] for line in q.stdout.decode(errors='replace').splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1;original=[p for p in original if str(p) not in mains and p.name not in ['temperature.o','meteo.o','MOD_meteo.o']]
  cfg=out/'forcing.dat';cfg.write_text('ENERGY26_FINITE_RUTTER_LIQUID_EXPORT_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n18\nLIQUID_EXPORT\n');env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY24='1',SWAP5_ENERGY26='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(cfg),OMP_NUM_THREADS='1',OMP_DYNAMIC='false');labels=['refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership']
  contexts=[('literal-extended','extended','literal'),('selected-extended','extended','selected'),('selected-private','private','selected'),('selected-old-caller','original108-old','selected')]
  for name,main,route in contexts:
   folder=out/name;folder.mkdir();bundle=build/route;objects=[bundle/(pathlib.Path(p).stem+'.o') for p in SOURCE_PATHS]+[bundle/'energy26_temperature.o',bundle/'MOD_meteo.o'];thermal=bundle/'private_b1_temperature.o' if route=='selected' else legacy/'temperature.o';exe=folder/('callback.exe' if os.name=='nt' else 'callback');execute([fc,*flags,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral','-Wl,--wrap=__mod_cropdevelopment_MOD_reset_crop','-Wl,--wrap=__mod_cropdevelopment_MOD_cropdevelopment',out/(main+'.o'),thermal,*objects,*original,tt/'libttutil.a','-o',exe],folder,'link','actual_links')
   for label in labels+([] if name=='selected-old-caller' else ['refuse-pending-export']):d=folder/label;d.mkdir();execute([exe,'checked','1','1',label,'1'],d,'run','thermal_driver_processes',env)
  folder=out/'pending-no-restore-witness';folder.mkdir();bundle=build/'selected';original_bridge,bridge_parent=selected_bridge();assert (bundle/'energy26_temperature.f90').read_bytes()==original_bridge
  witness_body,witness_inverse=transform(original_bridge,[('  call put_b1_private105(private_before112,private_status112)','  ! Test-only witness omits the private restore; every physical and public rollback statement literal.',1)],'Test-only actual pending-refusal private-mutation witness; no production artifact or equation changed')
  source=folder/'energy26_temperature_no_restore.f90';source.write_bytes(witness_body);(folder/'BRIDGE_WITNESS_INVERSE112.json').write_text(json.dumps(witness_inverse,indent=2)+'\n');execute([fc,*flags,'-I',bundle,'-I',legacy,'-I',tt,'-J',folder,'-c',source,'-o',folder/'witness_bridge.o'],folder,'compile-witness','observer_bridge_compiles')
  objects=[bundle/(pathlib.Path(p).stem+'.o') for p in SOURCE_PATHS]+[folder/'witness_bridge.o',bundle/'MOD_meteo.o'];exe=folder/('callback.exe' if os.name=='nt' else 'callback');execute([fc,*flags,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral','-Wl,--wrap=__mod_cropdevelopment_MOD_reset_crop','-Wl,--wrap=__mod_cropdevelopment_MOD_cropdevelopment',out/'private.o',bundle/'private_b1_temperature.o',*objects,*original,tt/'libttutil.a','-o',exe],folder,'link','actual_links');d=folder/'refuse-pending-export';d.mkdir();execute([exe,'checked','1','1','refuse-pending-export','1'],d,'run','thermal_driver_processes',env)
  before=(d/'PRIVATE_PENDING_BEFORE.bin').read_bytes();after=(d/'PRIVATE_PENDING_AFTER.bin').read_bytes();changed=sum(x!=y for x,y in zip(before,after));assert len(before)==len(after) and changed>0
  assert (d/'EXPORT_PENDING_BEFORE.bin').read_bytes()==(d/'EXPORT_PENDING_AFTER.bin').read_bytes() and (d/'PENDING_PHYSICAL_BEFORE.bin').read_bytes()==(d/'PENDING_PHYSICAL_AFTER.bin').read_bytes()
  r['pending_no_restore_observer']=dict(role='TEST_ONLY_ACTUAL_POST_B1_PENDING_PRIVATE_GAP_WITNESS_NOT_PRODUCTION_PASS',actual_private_changed_bytes=changed,complete_private_bytes=len(before),export_owner_and_physical_globals_unchanged=True,source_inverse=witness_inverse,numerical_effect_on_later_solution_not_inferred=True,production_bundle_or_original_provider_modified=False);save()
  for label in labels:
   base=out/'literal-extended'/label;checks={}
   for name in ['selected-extended','selected-private','selected-old-caller']:
    checks[name]={}
    for file in PUBLIC:
     raw=(base/file).read_bytes();actual=(out/name/label/file).read_bytes()
     if name=='selected-old-caller' and file in ['CANOPY_REFUSAL_BEFORE.bin','CANOPY_REFUSAL_AFTER.bin']:assert len(raw)==248 and len(actual)==44 and actual==raw[:44]
     else:assert actual==raw,(label,name,file)
     checks[name][file]=H(actual)
   for name in ['literal-extended','selected-extended','selected-private']:
    before=(out/name/label/'CANOPY_REFUSAL_BEFORE.bin').read_bytes();after=(out/name/label/'CANOPY_REFUSAL_AFTER.bin').read_bytes();assert len(before)==248 and before==after
   d=out/'selected-private'/label;before=(d/'PRIVATE_BEFORE.bin').read_bytes();after=(d/'PRIVATE_AFTER_REFUSAL.bin').read_bytes();direct=(d/'PRIVATE_DIRECT.bin').read_bytes();retry=(d/'PRIVATE_RETRY.bin').read_bytes();assert before==after and direct==retry and direct!=before;header=struct.unpack_from('<13q',before);assert header[3]==header[5]==34 and header[4]==-1
   r['contexts'][label]=dict(public_results_inputs_traces_exact_to_literal=checks,actual_old_compiled_caller_observed_inventory_bytes=44,new_complete_semantic_export_owner_bytes=204,new_combined_pending_observation_bytes=248,managed_refusal_export_owner_changed_bytes=0,complete_private_snapshot_bytes=len(before),private_header=list(header),dynamic_fAir_count=34,managed_refusal_private_changed_bytes=0,meaningful_private_accepted_transition_observed=True,private_direct_retry_exact=True,direct_retry_entire_export_owner_not_claimed_equal_across_distinct_preparation_epochs=True,invalid_header_and_payload_import_controls=2,no_external_restore_between_managed_refusal_and_retry=True);save()
  for name in ['literal-extended','selected-extended','selected-private']:
   d=out/name/'refuse-pending-export';before=(d/'EXPORT_PENDING_BEFORE.bin').read_bytes();after=(d/'EXPORT_PENDING_AFTER.bin').read_bytes();assert len(before)==204 and before==after and struct.unpack_from('<i',before,124)[0]==1 and struct.unpack_from('<d',before,24)[0]>0
   assert (d/'PENDING_PHYSICAL_BEFORE.bin').read_bytes()==(d/'PENDING_PHYSICAL_AFTER.bin').read_bytes();result=(d/'PENDING_REFUSAL112.txt').read_text().split();assert int(result[0])!=0 and result[1]=='T' and float(result[2])==float(result[3])>0
   private=None
   if name=='selected-private':a=(d/'PRIVATE_PENDING_BEFORE.bin').read_bytes();b=(d/'PRIVATE_PENDING_AFTER.bin').read_bytes();assert a==b;private=dict(bytes=len(a),changed_bytes=0)
   r['pending_contexts'][name]=dict(status='ACTUAL_POST_B1_PENDING_HARVEST_REFUSAL_WITH_WITNESS_AND_UNCHANGED_OWNER',export_owner_bytes=204,export_owner_changed_bytes=0,pending_flag_still_true=True,actual_positive_staged_stock=float(result[2]),actual_refusal_status=int(result[0]),physical_globals_unchanged=True,private=private,no_fabricated_final_zero_or_harvest_reset=True,valid_retry_while_incomplete_not_attempted=True)
  assert r['neutral_caller_compiles']==2 and r['observer_bridge_compiles']==1 and r['actual_links']==5 and r['thermal_driver_processes']==16;assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');r.update(status='CURRENT_PUBLIC112_N34_OPAQUE_PRIVATE_COMPLETE_EXPORT_OWNER_MANAGED_REFUSAL_OLD_CALLER_AND_DIRECT_RETRY_PASS',qualified_scope='Manufactured34-node initialized shape, accepted warm prefix, three genuine post-B1 refusals, exact complete private/export-owner refusal state and physical/direct-retry preservation; additional actual post-B1 pending-event controls with omitted-restore mutation witness, no field-period or universal private-water/crop claim');save();print(json.dumps({k:r[k] for k in ['status','optimization','neutral_caller_compiles','observer_bridge_compiles','actual_links','thermal_driver_processes']}));return r
 except BaseException as e:r.update(status='CURRENT_PUBLIC112_ORIGINAL_PRIVATE_CALLBACK_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));save();(out/'ORIGINAL_EXCEPTION112.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--provider-build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.build.resolve(),a.provider_build.resolve(),a.output.resolve())
