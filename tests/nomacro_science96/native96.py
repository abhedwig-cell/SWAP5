"""Four-unit fresh native E08 correction/refusal with source-bound independent read."""
import argparse,json,os,platform,shutil,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science96.native_scope96 import scope
from tests.nomacro_science96.build_actual96 import build
from tests.nomacro_science96.read_actual96 import read
def main(output,opt,preflight=False):
 actor,s,a=scope()
 if preflight:print(json.dumps(dict(status='NATIVE96_LITERAL_LOCAL_CORRECTION_AND_INDEPENDENT_PHYSICS_PREFLIGHT_PASS',actual_source=actor,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir(parents=True);context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt;fc=Path(shutil.which('gfortran')).resolve();assert fc.is_file();runtime={};queries=[]
 if os.name=='nt':
  for p in sorted(fc.parent.glob('*.dll')):runtime[p.name]=dict(path=str(p),sha256=H(p.read_bytes()))
  assert all(n in runtime for n in ['libgfortran-5.dll','libquadmath-0.dll'])
 else:
  for name in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']:
   cmd=[str(fc),'-print-file-name='+name];q=subprocess.run(cmd,capture_output=True,check=True,timeout=30);p=Path(q.stdout.decode().strip()).resolve();assert p.is_file();queries.append(dict(argv=cmd,stdout=q.stdout.decode(),returncode=q.returncode));runtime[name]=dict(path=str(p),sha256=H(p.read_bytes()))
 record=dict(status='BEFORE_NATIVE96_CORRECTION_BUILD',actual_source=actor,input_context=context,native_system=platform.system(),native_machine=platform.machine(),native_python=sys.version,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},compiler=str(fc),compiler_sha256=H(fc.read_bytes()),current_runtime=runtime,additional_compiler_identity_queries=queries,selection_sha256=H(git('show','HEAD:tests/nomacro_science96/SELECT_NATIVE96.json')),all_compiler_products_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},original95_failure_and_difference_roles_preserved=True,original_hydraulic_thermal_or_project_periods_reexecuted=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(output/'NATIVE96.json').write_text(json.dumps(record,indent=2)+'\n')
 persist();requests=output/'requests';requests.mkdir();names=sorted(n for n in a.manifest['files'] if n.startswith('requests/'));assert len(names)==7
 for name in names:p=output/name;assert p.parent==requests;p.write_bytes(a.read(name))
 bundle=output/'build';bundle.mkdir();build(requests,bundle,opt);b=json.loads((bundle/'BUILD96.json').read_bytes());assert b['actual_source']==actor and b['actual_compiles']==4 and b['actual_links']==b['actual_model_processes']==1 and b['actual_E08_trial_calls']==6
 r=read(bundle,output/'PRODUCER_BALANCE_READ96_V1.json',expected_producer=actor);assert json.loads((output/'PRODUCER_BALANCE_READ96_V1.json').read_bytes())==r and r['actual_independent_reader_source']==r['actual_E08_producer']==actor and r['count']==8 and r['source_bindings_actually_rederived']==36
 assert scope()[0]==actor;record.update(status='NATIVE96_FRESH_ACTUAL_WATER_CONSERVATIVE_CORRECTION_AND_REAL_MASS_REFUSALS_READ',actual_compiles=4,actual_links=1,actual_model_processes=1,actual_E08_trial_calls=6,positive_complete_sensible_corrections=3,original_real_water_guard_refusals=3,physical_controls_refused=8,actual_source_bindings_rederived=36,maximum_cell_energy_residual_J_cm2=r['maximum_cell_energy_residual_J_cm2'],maximum_column_energy_residual_J_cm2=r['maximum_column_energy_residual_J_cm2'],maximum_rational_temperature_difference_C=r['maximum_rational_temperature_difference_C'],full_original_project_energy_corrected=False,production_default_B1_patch_selected=False);persist();print(json.dumps({k:record[k] for k in ['status','actual_source','input_context','actual_compiles','actual_links','actual_model_processes','actual_E08_trial_calls','positive_complete_sensible_corrections','original_real_water_guard_refusals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.opt,a.preflight_only)
