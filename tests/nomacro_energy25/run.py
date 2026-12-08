"""Private B1 bytes versus accepted state and poison-safe next-trial ownership."""
import argparse,hashlib,json,os,re,shutil,struct,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest();BASE='37be797668720cf2c3acd8baf2c0a4fe3bddbd76'
from tests.nomacro_energy25.coff import expose as expose_coff
from tests.nomacro_energy25.elf import expose as expose_elf
from tests.nomacro_energy25.helper import source as helper_source,STUB,ORDER
from tests.nomacro_energy25.render_driver import render
from app.soil_energy24 import original_project as model

def run(output,bundle,provider,bottom=1,reused=None):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 changes=subprocess.check_output(['git','diff','--name-status',BASE,'HEAD'],cwd=ROOT).decode().splitlines();assert changes and all(row.startswith('A\t') and (row.split('\t')[1].startswith(('tests/nomacro_energy25/','integration/nomacro-energy25/')) or row.split('\t')[1]=='.github/workflows/nomacro-energy25.yml') for row in changes)
 output.mkdir(exist_ok=False);start=time.monotonic();meta=json.loads((bundle/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'));gcc=Path(shutil.which('gcc'));pin=H(compiler.read_bytes());assert meta['compiler_sha256']==pin and meta['optimization'] in ('O0','O2')
 for path,value in meta['sources'].items():assert H((ROOT/path).read_bytes())==value
 original=provider/'swap-obj/temperature.o';original_bytes=original.read_bytes();assert H(original_bytes)==meta['original_temperature_object_sha256']
 visible,visibility=(expose_elf if original_bytes.startswith(b'\x7fELF') else expose_coff)(original_bytes);(output/'original-temperature.o').write_bytes(original_bytes);(output/'visible-temperature.o').write_bytes(visible);(output/'VISIBILITY.json').write_text(json.dumps(visibility,indent=2)+'\n')
 body,driver_identity=render();(output/'driver.f90').write_bytes(body);c,helper_identity=helper_source(visibility);(output/'observer.c').write_bytes(c);(output/'stub.c').write_bytes(STUB);commands=[]
 def command(cmd,label,**kwargs):
  commands.append(cmd);q=subprocess.run(cmd,cwd=kwargs.pop('cwd',output),capture_output=True,timeout=60,**kwargs);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q
 flags=['-O0','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];includes=['-I',str(bundle),'-I',str(provider/'swap-obj'),'-J',str(output)]
 if not reused:
  command([str(compiler),*flags,*includes,'-c',str(output/'driver.f90')],'compile-one-neutral-caller')
  for name in ('observer','stub'):command([str(gcc),'-O0','-std=c11','-ffp-contract=off','-c',str(output/(name+'.c'))],'compile-'+name)
 original_objects=sorted((provider/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,original_objects)]).decode();mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1
 common=[p for p in original_objects if str(p) not in mains and p.name not in ('temperature.o','meteo.o','MOD_meteo.o')]+[bundle/'MOD_meteo.o']+[bundle/(Path(p).stem+'.o') for p in model.SOURCE_PATHS]+[bundle/'energy24_temperature.o']
 binaries={}
 if reused:
  prior=json.loads((reused/'RESULT.json').read_bytes());assert prior['compiler_sha256']==pin and prior['driver_identity']==driver_identity and prior['helper_identity']==helper_identity and prior['reused_original_B1_object_sha256']==H(original_bytes)
  for label in ('baseline','visible'):binaries[label]=reused/(label+'.exe');assert binaries[label].is_file()
 else:
  for label,temp,observer in [('baseline','original-temperature.o','stub.o'),('visible','visible-temperature.o','observer.o')]:
   binary=output/(label+'.exe');cmd=[str(compiler),'-'+meta['optimization'],'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral',str(output/'driver.o'),str(output/observer),*map(str,common),str(output/temp),str(provider/'ttutil-obj/libttutil.a'),'-o',str(binary)];command(cmd,'link-'+label);binaries[label]=binary
 binary_pins={k:H(p.read_bytes()) for k,p in binaries.items()};assert bottom in (1,2)
 config=output/'energy24.dat';config.write_text('ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n18\n',encoding='ascii');reports={}
 physical=['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','DIRECT_CONTROL_STATE.bin','DIRECT_CANOPY_HEAT.bin','CONTROL_VALUES.txt']
 for label in ('gross','tiny-interception','refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership'):
  modes=('baseline','visible','finite-poison','nan-poison') if not label.startswith('refuse-') else ('baseline','visible');outputs={}
  for mode in modes:
   directory=output/(label+'-'+mode);directory.mkdir();env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY24='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(config),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
   q=subprocess.run([str(binaries['baseline' if mode=='baseline' else 'visible']),mode,'1',str(bottom),label,'1'],cwd=directory,env=env,capture_output=True,timeout=30);(directory/'stdout').write_bytes(q.stdout);(directory/'stderr').write_bytes(q.stderr);assert q.returncode==0,(label,mode,q.stdout,q.stderr);outputs[mode]=directory
  for mode,directory in outputs.items():
   for name in physical:assert (directory/name).read_bytes()==(outputs['baseline']/name).read_bytes(),(label,mode,name)
  report=dict(visibility_only_numerical_outputs_exact=True,all_complete_numerical_trace_sha256={n:H((outputs['baseline']/n).read_bytes()) for n in physical},actual_reachable_previous_accepted_step=True)
  if label.startswith('refuse-'):
   d=outputs['visible'];baseline=outputs['baseline'];maximum,private_bytes,n=map(int,(d/'PRIVATE_LAYOUT.txt').read_text().split());before=(d/'PRIVATE_REFUSAL_BEFORE.bin').read_bytes();after=(d/'PRIVATE_REFUSAL_AFTER.bin').read_bytes();assert len(before)==len(after)==private_bytes and maximum==5000 and n==3
   changed=[]
   for k,name in enumerate(ORDER):
    a,b=before[k*maximum*8:(k+1)*maximum*8],after[k*maximum*8:(k+1)*maximum*8]
    if a!=b:changed.append(name)
   assert 'tmpold' in changed and before[8*maximum*8:8*maximum*8+128]==after[8*maximum*8:8*maximum*8+128]
   for kind in ('INPUT','PHYSICAL'):assert (d/('REFUSAL_'+kind+'_BEFORE.bin')).read_bytes()==(d/('REFUSAL_'+kind+'_AFTER.bin')).read_bytes()
   assert (d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes();assert (d/'CANOPY_REFUSAL_BEFORE.bin').read_bytes()==(d/'CANOPY_REFUSAL_AFTER.bin').read_bytes()
   for a,b in [('DIRECT_CONTROL_STATE.bin','RETRY_STATE.bin'),('DIRECT_CANOPY_HEAT.bin','RETRY_CANOPY_HEAT.bin'),('DIRECT_ACCEPTED_PRIVATE.bin','RETRY_ACCEPTED_PRIVATE.bin')]:assert (d/a).read_bytes()==(d/b).read_bytes()
   for name in ('RETRY_STATE.bin','RETRY_CANOPY_HEAT.bin','REFUSAL_PHYSICAL_BEFORE.bin','REFUSAL_PHYSICAL_AFTER.bin','REFUSAL_INPUT_BEFORE.bin','REFUSAL_INPUT_AFTER.bin'):assert (baseline/name).read_bytes()==(d/name).read_bytes()
   report.update(strict_private_workspace_bytes_restored=False,actual_changed_work_vectors=changed,actual_previous_tmpold_first3=list(struct.unpack('<3d',before[:24])),actual_refused_tmpold_first3=list(struct.unpack('<3d',after[:24])),configuration_descriptors_unchanged=True,complete_public_thermal_and_original_inputs_restored=True,pending_inventory_initial_heat_unchanged=True,accepted_physical_heat_and_private_retry_exact=True,original_B1_mutation_exercised=True)
  else:report.update(finite_workspace_poison_next_valid_numerical_outputs_exact=True,NaN_workspace_poison_next_valid_numerical_outputs_exact=True,configuration_descriptors_and_initial_table_not_poisoned=True)
  reports[label]=report
 assert original.read_bytes()==original_bytes
 result=dict(status='PRIVATE_B1_WORKSPACE_BYTE_CHANGE_OBSERVED_WITH_EXACT_ACCEPTED_RETRY_AND_POISON_SAFE_OUTPUT_LOCAL',actual_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),baseline=BASE,reused_actual_energy24_bundle_source=meta['actual_source'],reused_actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),compiler_sha256=pin,C_observer_compiler_sha256=H(gcc.read_bytes()),reused_original_B1_object_sha256=H(original_bytes),visibility=visibility,driver_identity=driver_identity,helper_identity=helper_identity,observations=reports,strict_all_private_bytes_restored=False,accepted_physical_rollback_and_exact_retry=True,workspace_source_overwrite_before_use_not_yet_admitted=True,configuration_heap_table_values_not_exercised_if_unallocated=True,production_source_compiles=0,original_legacy_compiles=0,new_neutral_Fortran_callers_compiled=1,new_C_observer_or_stub_units_compiled=2,original_project_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 result.update(top_heat_boundary=1,bottom_heat_boundary=bottom,executed_binary_sha256=binary_pins,reused_bridge_optimization=meta['optimization'],retained_original_donor_flags=meta['parent_BUILD']['identity']['donor_flags'])
 if reused:result.update(actual_binary_method_source=prior['actual_method_source'],reused_images_RESULT_sha256=H((reused/'RESULT.json').read_bytes()),new_neutral_Fortran_callers_compiled=0,new_C_observer_or_stub_units_compiled=0)
 assert all(H(p.read_bytes())==binary_pins[k] for k,p in binaries.items())
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('visibility','driver_identity','helper_identity','observations')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);p.add_argument('--bottom',type=int,choices=[1,2],default=1);p.add_argument('--reuse-images',type=Path);a=p.parse_args();run(a.output.resolve(),a.bundle.resolve(),a.provider_build.resolve(),a.bottom,a.reuse_images)
