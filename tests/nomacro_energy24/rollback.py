"""Actual B1 mutation/refusal with preserved thermal, original input and finite heat state."""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy24 import original_project as model
from tests.nomacro_energy24.render_rollback import render
from tests.nomacro_energy24.reference_original import reference
def run(output,bundle,provider,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);meta=json.loads((bundle/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'));assert meta['optimization']==opt and H(compiler.read_bytes())==meta['compiler_sha256']
 for p,pin in meta['sources'].items():assert H((ROOT/p).read_bytes())==pin
 body,inverse=render();(output/'driver.f90').write_bytes(body);(output/'DRIVER_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n')
 original=sorted((provider/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,original)]).decode();mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1
 original=[p for p in original if str(p) not in mains and p.name not in ('meteo.o','MOD_meteo.o')]+[bundle/'MOD_meteo.o']
 objects=[bundle/(Path(p).stem+'.o') for p in model.SOURCE_PATHS]+[bundle/'energy24_temperature.o'];binary=output/'rollback.exe'
 cmd=[str(compiler),'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(bundle),'-I',str(provider/'swap-obj'),str(output/'driver.f90'),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral',*map(str,original+objects),str(provider/'ttutil-obj/libttutil.a'),'-o',str(binary)]
 q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/'link.stderr').write_bytes(q.stderr);(output/'COMMAND.json').write_text(json.dumps(cmd,indent=2)+'\n');assert q.returncode==0,q.stderr
 config=output/'energy24.dat';config.write_text('ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n18\n',encoding='ascii');observe,method,reference_inverse=reference();(output/'REFERENCE_OBSERVER.py').write_bytes(method);reports={}
 for label in ('gross','tiny-interception','refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership'):
  d=output/label;d.mkdir();env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY24='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(config),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
  q=subprocess.run([str(binary),'checked','1','1',label,'1'],cwd=d,env=env,capture_output=True,timeout=30);(d/'stdout').write_bytes(q.stdout);(d/'stderr').write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
  report=dict(observation=observe(d,independent_same_time_trials=True),role='Separate direct/refusal/retry transactions at one controlled time; no period/cold-continuation claim')
  if label.startswith('refuse-'):
   for kind in ('PHYSICAL','INPUT'):assert (d/('REFUSAL_'+kind+'_BEFORE.bin')).read_bytes()==(d/('REFUSAL_'+kind+'_AFTER.bin')).read_bytes()
   assert (d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes()
   assert (d/'DIRECT_CONTROL_STATE.bin').read_bytes()==(d/'RETRY_STATE.bin').read_bytes()
   assert (d/'CANOPY_REFUSAL_BEFORE.bin').read_bytes()==(d/'CANOPY_REFUSAL_AFTER.bin').read_bytes()
   assert (d/'DIRECT_CANOPY_HEAT.bin').read_bytes()==(d/'RETRY_CANOPY_HEAT.bin').read_bytes()
   report.update(actual_B1_mutation=True,thermal_and_original_inputs_exactly_restored=True,pending_inventory_and_initial_heat_exact=True,accepted_finite_heat_retry_exact=True)
  reports[label]=report
 r=dict(status='ACTUAL_B1_FINITE_HEAT_ROLLBACK_AND_EXACT_RETRY_LOCAL_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_binary_bundle_source=meta['actual_source'],compiler_sha256=meta['compiler_sha256'],optimization=opt,positive_contexts=2,managed_refusals=3,late_leaf_refusals=2,production_source_recompiles=0,original_legacy_compiles=0,original_project_periods_executed=0,actual_original_integral_used_in_this_fixture=False,observations=reports,reference_inverse=reference_inverse,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('observations','reference_inverse')}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.bundle.resolve(),a.provider_build.resolve(),a.opt)
