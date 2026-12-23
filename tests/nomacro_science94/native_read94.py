"""Actual-source-bound new native reader; unchanged local numerical algorithms."""
import argparse,contextlib,io,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science94.native_scope94 import scope
from tests.nomacro_science94 import read_closed94,read_e08_comparison94
def read(directory,output):
 actor,sel,ar=scope();b=json.loads((directory/'BUILD.json').read_bytes());assert b['actual_source']==actor and b['native_actor'] and b['all13_compiler_objects_fresh_current_host'] and not b['historical_compiler_product_ABI_reuse'] and not b['reused_objects']
 assert b['status']=='NATIVE94_FRESH13_ORIGINAL_AND_UNCHANGED_CONSERVATIVE_COMPONENTS_READ_PENDING' and b['actual_compiles']==13 and b['actual_links']==b['actual_model_processes']==2 and b['actual_original_thermal_steps']==b['actual_E08_trials']==4
 assert b['selection_sha256']==H(git('show','HEAD:tests/nomacro_science94/SELECT_NATIVE94.json')) and b['source_unit_sha256']==sel['native_unit_sha256']
 assert len(b['events'])==17 and all(e['returncode']==0 for e in b['events'])
 for e in b['events']:
  for stream in ['stdout','stderr']:assert H((directory/(e['kind']+'.'+stream)).read_bytes())==e[stream+'_sha256']
 for group,recipe in [('original','BUILD94.json'),('e08','BUILD_E08_94.json')]:
  f=directory/group;q=json.loads((f/recipe).read_bytes());assert q==b['subrecipes'][group] and q['actual_source']==actor and q['all_compiler_objects_fresh_current_host'] and not q['historical_compiler_product_ABI_reuse']
  for key,sha in sel['native_unit_sha256'].items():
   if key.startswith(group+'/'):assert H((f/key.split('/',1)[1]).read_bytes())==sha
  for name,sha in q['compiled_objects'].items():assert H((f/name).read_bytes())==sha
  for name,sha in q['fresh_modules'].items():assert H((f/name).read_bytes())==sha
  assert H((f/(group+'94.exe')).read_bytes())==q['executable_sha256'] and q['flags']==sel['flags'][group][b['optimization']]
 output.parent.mkdir(parents=True,exist_ok=True)
 with contextlib.redirect_stdout(io.StringIO()):
  original=read_closed94.read(directory/'original',output.parent/'PRODUCER_ORIGINAL_READ94.json',expected_producer=actor)
  conservative=read_e08_comparison94.read(directory/'e08',output.parent/'PRODUCER_E08_READ94.json',expected_producer=actor,expected_original_producer=actor)
 assert original['original_conduction_cases_pass']==4 and original['closed_inventory_cases_pass']==original['closed_inventory_cases_failure']==2 and all(r['every_cell_and_column_balance_pass'] for r in conservative['rows'])
 r=dict(status='NATIVE94_ORIGINAL_NEGATIVE_INVENTORIES_AND_UNCHANGED_CONSERVATIVE_FULL_SENSIBLE_GATES_PASS',actual_producer=actor,actual_independent_reader=actor,input_context=b['input_context'],actual_compiles=13,actual_links=2,actual_component_processes=2,actual_original_thermal_steps=4,actual_E08_trials=4,original_conduction_equation_cases_pass=4,original_closed_inventory_control_cases_pass=2,original_closed_inventory_cases_failure_preserved=2,E08_complete_sensible_cases_pass=4,maximum_E08_independent_column_residual_J_cm2=max(abs(x['independent_closed_column_inventory_change_J_cm2']) for x in conservative['rows']),original_raw_results=b['subrecipes']['original']['raw_results'],E08_raw_results=b['subrecipes']['e08']['raw_results'],original_report_sha256=H((output.parent/'PRODUCER_ORIGINAL_READ94.json').read_bytes()),E08_report_sha256=H((output.parent/'PRODUCER_E08_READ94.json').read_bytes()),full_original_project_admissibility_established=False,production_default_B1_heat_defect_established=False,B1_patch_selected=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,original_project_periods=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.directory,a.output)
