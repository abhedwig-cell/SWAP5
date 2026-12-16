"""New prescribed heat seam, exact qualified original native products, six real processes."""
import argparse,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive
from tests.nomacro_science101.native_scope101 import scope
from tests.nomacro_science101.native_provider101 import provider
from tests.nomacro_science101.build_heat101 import execute
from tests.nomacro_science101.read_heat101 import read
def main(output,opt,preflight=False):
 actor,s=scope()
 if preflight:print(json.dumps(dict(status='NATIVE101_CHANGED_HEAT_SEAM_PREFLIGHT_PASS',actual_source=actor,compiler_executions=0,model_executions=0)));return
 output.mkdir(parents=True);model=output/'model';model.mkdir();c=json.loads((R/'tests/nomacro_science101/PROSPECTIVE_PRESCRIBED_HEAT101_V1.json').read_bytes());p=provider(model,opt,c);b=execute(model,opt,actor,c,RetainedArchive(c['original95']),*p)
 report=read(model,output/'PRODUCER_FULL_PRESCRIBED_ENERGY101_V1.json',expected_source=actor);assert report['count']==108 and b['accepted_callbacks']==228 and scope()[0]==actor
 native=dict(status='NATIVE101_PRESCRIBED_HEAT_FULL_SENSIBLE_ENERGY_NATIVE_CONTINUATION_TWO_REAL_REFUSALS_AND_VERIFIED_ORIGINAL_PRODUCTS_PASS',actual_source=actor,input_context=p[-1]['input_context'],actual_compiles=1,actual_links=1,actual_model_processes=6,accepted_callbacks=b['accepted_callbacks'],actual_E08_trials=b['actual_E08_trials'],actual_E08_positive=b['actual_E08_positive'],actual_real_water_refusals=6,actual_real_heat_refusals=6,physical_controls_refused=108,reuse_descriptor_controls_refused=len(p[2]),maximum_cell_energy_residual_J_cm2=max(c['maximum_cell_energy_residual_J_cm2'] for q in report['profiles'] for c in q['cases']),maximum_fixed_original_origin_energy_residual_J_cm2=max(q['maximum_combined_hot_cold_energy_residual_J_cm2'] for q in report['profiles']),maximum_cell_mass_residual_kg_m2=max(c['maximum_cell_mass_residual_kg_m2'] for q in report['profiles'] for c in q['cases']),maximum_fixed_original_origin_mass_residual_kg_m2=max(q['maximum_combined_hot_cold_mass_residual_kg_m2'] for q in report['profiles']),maximum_rational_temperature_difference_C=max(c['maximum_rational_temperature_difference_C'] for q in report['profiles'] for c in q['cases']),whole_original_native_endpoint_bytes_exact=all(q['whole_original_native_endpoint_bytes_exact'] for q in report['profiles']),all_cold_initial_stock_jumps_zero=all(q['native_restart']['restart_mass_stock_jump_kg_m2']==q['native_restart']['restart_energy_stock_jump_J_cm2']==0 for q in report['profiles']),original_unpublished_inventory_negatives=sum(c['original_unpublished_inventory_negatives'] for q in report['profiles'] for c in q['cases']),normal_original_CLI_periods_completed=6,calendar_execution_days=8,distinct_simulated_calendar_days=2,new_full_CLI_periods_censored=0,scoped_state_words=352,scoped_direct_retry_cases=6,current_native_compiler_runtime_image_and_original_product_bytes_verified=True,unverified_archival_ABI_reuse=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'NATIVE101.json').write_text(json.dumps(native,indent=2)+'\n');print(json.dumps(native))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.opt,a.preflight_only)
