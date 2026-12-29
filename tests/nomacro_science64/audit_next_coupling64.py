"""Read exact admitted source; separate actual hydraulic and prescribed thermal scopes."""
import hashlib,json,subprocess
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent
BASE='85d17a6f19a90efa050e06390385151da47408e7'
def blob(n):return subprocess.check_output(['git','show',BASE+':'+n],cwd=R)
paths=['integration/nomacro-science63/CONTRACT.json','tests/nomacro_science63/INTERFACE_AND_STATE_PLAN_V1.json','src/process/mod_surface_gas_energy63.f90','src/process/mod_profile_gas_soil_energy62.f90','integration/nomacro-energy52/STATUS.json','tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json','app/soil_energy52/runtime.f90','app/soil_energy52/owner.f90','tests/nomacro_energy52/read_application.py','app/soil_energy08/packet.f90','integration/nomacro-science55/ENERGY_BOUNDARY_CONTRACT.md','integration/nomacro-science55/STATUS.json','integration/nomacro-science54/STATUS.json']
bodies={n:blob(n)for n in paths};stock=json.loads(bodies['tests/nomacro_science63/INTERFACE_AND_STATE_PLAN_V1.json']);water=json.loads(bodies['tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json']);thermal=bodies['src/process/mod_surface_gas_energy63.f90'].decode()
assert water['original_input_SWTILL']==water['original_input_SWMACRO']==0 and water['original_input_SWBOTB']==6
assert water['manufactured_not_historical_or_field_parameters'] and water['B1_default_and_SRC_literal']
assert 'No private water/crop access.' in stock['dependency_roles']
assert 'actual surface heated export' in stock['water_and_gas'] and 'local displacement' in stock['water_and_gas']
assert 'call inspect_profile_gas62' in thermal and 'call HeadCalc' not in thermal and 'use variables' not in thermal
assert 'r%water_face(1)=-qtop*dt' in bodies['app/soil_energy52/runtime.f90'].decode()
e52=json.loads(bodies['integration/nomacro-energy52/STATUS.json']);s55=json.loads(bodies['integration/nomacro-science55/STATUS.json']);s54=json.loads(bodies['integration/nomacro-science54/STATUS.json'])
assert e52['actual_original_water_transition_qualified'] and not e52['whole_SWAP_energy_qualified']
assert not s55['accepted_original_trajectory_defect_established'] and not s54['full_private_inventory_qualified']
source={n:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())for n,b in bodies.items()}
report=dict(schema='SCIENCE64_EXACT_SOURCE_COUPLING_GAP_AUDIT_V1',actual_source=BASE,source_inventory=source,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,old_closed_owners_executed=False,
 qualified_scopes_reused=[dict(owner='E52',scope=e52['qualification_scope'],actual_science=e52['actual_original_water_scientific_actor'],actual_raw=e52['actual_original_water_native_raw']),dict(owner='SCIENCE63',scope='Complete surface-atmosphere plus prescribed-water dry-gas rigid equal-density freezing N1/N2/N4/N34 control-volume energy and atomic own state',actual_science='ef125d4aae16dbc8f2c21640d106c6783e35717d',actual_raw='4fd8b66ef47b4e277e2161cdbe2d2c21a8726027',actual_independent_read='06497b8d78f60bbc31b03c134d4a0c77823ac462')],
 unqualified_composition='Neither immutable scope establishes the coupled original hydraulic caller plus63 freezing/atmosphere transaction:52 is actual-water warm-soil with declared donor/displacement model;63 owns thermal and surface state but receives remaining soil water transports as external prescribed forcing. Combining their PASS labels is not a new coupled proof.',
 next_dependency_order=[
  'Locate the original accepted hydraulic pressure and water state from retained input/native bytes, including saturated cells; do not infer original pressure from saturated mass.',
  'Declare which physical model is being coupled: original conduction B1 or explicit new water/ice/gas calorics. Declare all actual surface/water/source/donor interfaces and reject incompatible double ownership.',
  'Audit every original mutable hydraulic dependency touched by repeated thermal/coupling trials; choose caller-owned staging or a demonstrated revalidation contract before any speculative retry against legacy globals.',
  'Persist a small discriminating prospective coupling contract, fixed budgets and expected cost before compiling or selecting new model executions. Reuse unchanged equations/native artifacts.',
  'Qualify real local and whole transactions, active donor availability, late refusal/direct retry and complete own cold state before application or historical claims.'
 ],
 numerical_B1_repair_selected=False,reason_no_default_repair='The actual admitted diagnostic establishes no accepted original trajectory or original B1 numerical defect. A fuller caloric model is an explicit model extension, not retrospective evidence of a default implementation defect.',
 missing_boundary_owners=['general pressure/freezing feedback and real hydraulic transaction coupling','universal private original water/crop rollback','general crop biomass/reaction and external reservoir thermal stock/ports when active'],
 excluded_pair_actual_selections=0,SWTILL1_with_SWBOTB9_excluded=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',root_task_active=True)
(W/'EXACT_SOURCE_COUPLING_GAP_AUDIT_V1.json').write_text(json.dumps(report,indent=2));print('EXACT_SOURCE64_COUPLING_GAP_IDENTIFIED_NO_MODEL_OR_GLOBAL_PROMOTION')
