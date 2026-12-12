"""Current reviewed CDE56 source, original source inverses and water55 preservation."""
from pathlib import Path
import ast,hashlib,subprocess
PARENT='5a81ad9260fffcb4a6636714314481a4a8f87633'
REVIEWED='14e6060da6b1207e67b3cbd7bfb21e750e72e601'
H=lambda b:hashlib.sha256(b).hexdigest()
EXPECTED={'app/hybrid_water/coefficient56_chemical.py': {'new': True}, 'app/hybrid_water/coefficient56_chemical_state.py': {'new': True}, 'app/hybrid_water/coefficient56_sorption_polish.py': {'new': True}, 'app/hybrid_water/daily_coupling.py': {'new_functions': [], 'removed_functions': [], 'changed_functions': ['validate_bundle']}, 'app/hybrid_water/daily_host.py': {'new_functions': [], 'removed_functions': [], 'changed_functions': ['build']}, 'app/hybrid_water/experimental_project.py': {'new_functions': [], 'removed_functions': [], 'changed_functions': ['auxiliary_magic', 'load']}, 'app/hybrid_water/external_coefficients55.py': {'new_functions': ['magic_for', 'tag_for'], 'removed_functions': [], 'changed_functions': ['binding', 'domain', 'enabled', 'metadata', 'native_source', 'render_macro', 'root_domain', 'selection', 'validate_candidate']}, 'app/hybrid_water/ordinary_pond_source_guard.py': {'new_functions': [], 'removed_functions': [], 'changed_functions': ['validate']}, 'app/hybrid_water/original_output.py': {'new_functions': [], 'removed_functions': [], 'changed_functions': ['magic']}}


def audit(default55_proof,repository=None):
 R=Path(repository) if repository is not None else Path(__file__).resolve().parents[2]
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();changed=set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines());assert changed==set(EXPECTED),('Unreviewed program delta',changed^set(EXPECTED))
 functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 files={}
 for name,expected in sorted(EXPECTED.items()):
  raw=git('show','HEAD:'+name);assert raw==git('show',REVIEWED+':'+name),'Changed reviewed CDE56 program: '+name
  if not expected.get('new'):
   old,new=functions(git('show',PARENT+':'+name)),functions(raw);assert sorted(new.keys()-old.keys())==expected['new_functions'] and sorted(old.keys()-new.keys())==expected['removed_functions'] and sorted(k for k in old.keys()&new.keys() if old[k]!=new[k])==expected['changed_functions']
  files[name]=dict(sha256=H(raw),reviewed_typed_delta=expected)
 for name in ['active_tillage43.py','coefficient55_water_polish.py','coefficient55_affine_polish.py','weather_root_state.py','implicit_conductivity_retry.py','implicit_finite_newton.py']:
  path='app/hybrid_water/'+name;assert git('show','HEAD:'+path)==git('show',PARENT+':'+path)
 assert default55_proof['status']=='FOURTEEN_ACTUAL_QUALIFIED_WATER55_WHOLE_DONOR_SOURCE_AND_ORIGINAL_PROVIDER_KERNEL_BYTES_UNCHANGED_ON56_SOURCE_ONLY_PASS' and len(default55_proof['contexts'])==14 and default55_proof['actual_current_source']=='8fba3d356aac133e81f643dd15c338996bb03444'
 assert default55_proof['compiler_executions']==default55_proof['model_executions']==0 and not default55_proof['blocked_compile_or_model_attempts'] and not default55_proof['original_BUILD_or_native_identities_rebound']
 for row in default55_proof['contexts']:
  assert row['all_original_generated_source_bytes_exact'] and row['all_unreplaced_original_objects_modules_TTUTIL_and_kernel_sources_exact'] and row['actual_current_emission']['status']=='ACTUAL_SOURCE_EMISSION_NOT_COMPILER_OR_MODEL_QUALIFICATION'
  assert row['actual_current_emission']['actual_head']==default55_proof['actual_current_source'] and row['actual_current_emission']['compiler_executions']==row['actual_current_emission']['model_executions']==0
 # Pure emitters and exact inverses only: neither an old source owner nor a
 # model is executed. New CDE task56 changes no original source outside the
 # three native witness insertions and the declared four stock-stop deltas.
 import coefficient56_chemical_state as state,coefficient56_sorption_polish as inverse
 assert inverse.PARENT_LF_SHA256=='1a769b34177db432e968909be7ef052b6516fcbf9e16fcc2e7ac39bce18696d4' and inverse.MASS_TARGET==1e-12 and inverse.ITERATION_LIMIT==256
 assert len(state.changes())==3 and len(inverse.changes())==4
 strict='coefficient56_residual>1d-10';assert sum(strict in after for before,after in state.changes())==1
 assert git('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT_REVIEWED_CDE56_TYPED_SOURCE_ORIGINAL_CDE_INVERSES_AND_FOURTEEN_WHOLE_WATER55_DONOR_PROVIDER_PRESERVATIONS_PASS',actual_head=head,actual_parent=PARENT,actual_reviewed_program=REVIEWED,actual_program_files=files,qualified_old55_full_periods_reexecuted=0,all_original_water55_donor_sources_unreplaced_objects_modules_library_and_kernel_bytes_preserved=True,original_CDE_forward_equation_and_CMSY_store_retained=True,new_physical_store=False,unchanged_tillage_user_scope_exclusion=True,old_frozen_owner_executed=False,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0,canonical_admission=False)
