"""Exact-source next-scope audit; reuse original admitted evidence, execute no model."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
BASE='2083ea288626197d2f3f615e3224aa5aa1ec5709';H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,p):return subprocess.check_output(['git','show',ref+':'+p],cwd=R)
def archive(ref,p,sha):
 raw=blob(ref,p);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 m=json.loads(z.read('MANIFEST.json'))
 for pin in m['files'].values():b=z.read(pin['member']);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
 return z,m
z,m=archive('2d1f2225dbe274a93592146c3df61fb252404261','integration/nomacro-science64/RAW/SCIENCE64_LOCAL_INPUT_BOUNDARY_V1.zip','e2efad270bf18b39a466426c38b3c0852757d86fcf44c29e5bb3ef91d9dd9386')
name='local/ORIGINAL_PRESSURE_NATIVE_READ_V1.json';pin=m['files'][name];pressure=json.loads(z.read(pin['member']))
assert pressure['decoded_native_records']==12 and pressure['original_pressure_at_internal_E52_intervals']=='UNKNOWN_NOT_CAPTURED_BY_THIS_BOUNDARY_READ'
assert len(pressure['variants'])==4
for variant in pressure['variants']:
 for row in variant['records']:
  assert len(row['head_cm'])==34 and row['positive_pressure_nodes']==list(range(23,35))
  assert min(row['temperature_C'])>=0 and row['pressure_was_read_not_inverted_from_water_mass']
paths=['src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90','src/process/mod_surface_gas_energy63.f90',
 'src/solver/mod_soil_water_solver_contract.f90','src/adapter/mod_reference_richards_legacy_binding.f90','app/soil_energy64/input_receipt.py',
 'tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json','app/soil_energy52/runtime.f90','integration/nomacro-science65/STATUS.json',
 'integration/nomacro-science65/CANONICAL_ADMISSION_RECEIPT.json','docs/architecture/invariants.md']
bodies={p:blob(BASE,p) for p in paths}
assert b'if(n/=2.or.' in bodies[paths[0]] and b'head0(2)' in bodies[paths[1]]
assert b'use mod_reference_richards_legacy_binding' in bodies[paths[0]] and b'w%richards%head_gradient' in bodies[paths[0]]
status=json.loads(bodies['integration/nomacro-science65/STATUS.json']);assert status['canonical_admitted'] and status['actual_code_M']=='fd8174298fc92c1516a0ddbfb6c0a9dead6c93ef'
original=json.loads(bodies['tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json']);assert original['original_input_SWTILL']==original['original_input_SWMACRO']==0 and original['original_input_SWBOTB']==6
report=dict(schema='SCIENCE66_EXACT_ORIGINAL_WARM_COLUMN_AND_INTERFACE_AUDIT_V1',baseline=BASE,source_inventory={p:dict(bytes=len(b),sha256=H(b)) for p,b in bodies.items()},
 reused_original_pressure_proof=dict(data='2d1f2225dbe274a93592146c3df61fb252404261',archive='integration/nomacro-science64/RAW/SCIENCE64_LOCAL_INPUT_BOUNDARY_V1.zip',logical_member=name,body_member=pin['member'],sha256=pin['sha256'],original_scientific_actor=pressure['original_scientific_actor']),
 actual_original_nodes=34,actual_original_native_boundaries=12,actual_original_native_contexts=4,actual_positive_pressure_nodes=list(range(23,35)),
 original_pressure_at_internal_intervals='UNKNOWN_NOT_CAPTURED',warm_input_receipt_ownership='Preserve actual H and paired theta/T/geometry; no saturated mass inverse or pressure clamp',
 current_qualified_coupling='Opt-in manufactured warm N2 actual Reference plus complete thermal63 energy and fixed own history; no original SWBOTB6 trajectory admission',
 concrete_remaining_seams=[
  'Qualified65 actual-water packet and parent deliberately restrict N2. Original retained warm boundary has34cells and12positive-pressure cells.',
  'The actual Darcy observation depends explicitly on the concrete Reference worker workspace. Keep this dependence inside a named adapter/solver observation seam; downstream energy clients should consume an explicit value contract, not solver scratch (invariant22).',
  'The original input uses SWBOTB6 while65 selects prescribed-flux bottom2. A new warm seed verification must name any changed boundary and cannot be called the original trajectory.',
  'Actual original internal H/Darcy observations were not retained by64 boundary decoding. Neither endpoint receipts nor continuity-reconstructed fluxes can substitute for independently observed current Darcy.',
  'Original active root, crop, reaction and external-reservoir thermal ports still need actual donor/stock ownership when selected; do not fit residuals or assume unknown donors.'
 ],
 next_dependency_order=['Extract exact original profile/material/provider inputs from retained Git, with source/writer identity; identify availability before selecting any new model run.',
 'Declare a solver-owned readonly transport observation adapter with immutable value output and unchanged fixed budgets; retain65 source and evidence literally.',
 'Propose one warm N34 actual-state transaction behind explicit boundary/physical compatibility, with complete own history/cold and local/exterior energy. Keep pressure/soil freezing feedback separate.',
 'Persist contract and small real production closure before local checked O0/O2; select only changed interfaces/physical scope, reuse unchanged energy63 and prior native65 proof.'],
 affected_architecture_invariants=[1,2,3,4,5,7,9,13,22,23,25],implementation_selected=False,new_physical_qualification=False,
 original_B1_heat_defect_established=False,production_B1_repair_selected=False,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,
 old_closed_owner_executed=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',SWTILL1_with_SWBOTB9_excluded=True,excluded_pair_actual_selections=0,root_task_active=True)
args.output.write_text(json.dumps(report,indent=2)+'\n')
print('Actual original warm N34 boundary and concrete transport/boundary/state gaps identified; no model replay or new qualification')
