"""Bind actual59 production and exact unchanged prior58 source/provider evidence."""
from pathlib import Path
import ast,hashlib,subprocess
PARENT='1d2a926f014a3bcc7abc9c1b3eceb5ddc16cbea4'
REVIEWED='d1dfb15cbd1ed1bf528de20a56dfea8219390a49'
PROGRAM_FILES={'app/hybrid_water/'+v for v in ['coefficient58_calendar.py','coefficient59_calendar.py','coefficient59_cde_water_clock.py','external_coefficients55.py','groundwater_cde_clock_source_guard.py','daily_host.py','daily_coupling.py','experimental_project.py','ordinary_pond_source_guard.py']}|{'tools/solute/run_water.py'}
H=lambda b:hashlib.sha256(b).hexdigest()


def audit(review,prior,interfaces,repository=None):
 R=Path(repository) if repository is not None else Path(__file__).resolve().parents[2];g=lambda *a:subprocess.check_output(['git',*a],cwd=R);head=g('rev-parse','HEAD').decode().strip()
 assert set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==PROGRAM_FILES
 assert review['actual_candidate']==REVIEWED and review['actual_parent']==PARENT and set(review['production_files'])==PROGRAM_FILES
 funcs=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 files={}
 for name in sorted(PROGRAM_FILES):
  raw=g('cat-file','blob','HEAD:'+name);assert raw==g('cat-file','blob',REVIEWED+':'+name) and H(raw)==review['production_files'][name]['sha256'];current=funcs(raw);expected=review['production_files'][name]['typed_delta']
  if expected.get('new_module'):
   assert subprocess.run(['git','cat-file','-e',PARENT+':'+name],cwd=R,capture_output=True).returncode!=0 and sorted(current)==expected['functions']
  else:
   old=funcs(g('cat-file','blob',PARENT+':'+name));assert expected==dict(added=sorted(current.keys()-old.keys()),removed=sorted(old.keys()-current.keys()),changed=sorted(k for k in old.keys()&current.keys() if old[k]!=current[k]))
  files[name]=dict(sha256=H(raw),typed_delta=expected)
 for name,digest in review['unchanged_constitutive_numerical_and_calendar_owner_modules'].items():assert H(g('cat-file','blob','HEAD:'+name))==digest and g('cat-file','blob','HEAD:'+name)==g('cat-file','blob',PARENT+':'+name)
 assert prior['status']=='CURRENT59_ALL_SIX_PRIOR58_COMPLETE_SOURCE_PROVIDER_OBJECT_INPUT_POLICY_BINDINGS_PASS' and len(prior['contexts'])==6 and not prior['blocked_calls'] and prior['compiler_executions']==prior['model_executions']==0 and not prior['old_BUILD_or_SOURCE_rebound'] and not prior['old_frozen_owner_executed']
 emission=prior['actual_candidate'];assert emission==review['prior_six_context_source_emission'] and not g('diff','--name-only',emission,REVIEWED,'--','app','src','reference')
 old=g('cat-file','blob',emission+':tools/solute/run_water.py');new=g('cat-file','blob',REVIEWED+':tools/solute/run_water.py');assert new.replace(b',host_module.COEFFICIENT59_CDE_WATER_CLOCK',b'',1)==old
 for row in prior['contexts']:assert row['complete_generated_sources_exact'] and row['provider_bytes_from_current_protected_original_provider_equal_original_admitted_BUILD_digests'] and row['actual_current_emission']['actual_head']==emission
 assert interfaces['status']=='EIGHT_ACTUAL59_SOURCE_ONLY_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED' and len(interfaces['contexts'])==8 and not interfaces['blocked_calls'] and interfaces['compiler_executions']==interfaces['model_executions']==0
 assert g('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT59_REVIEWED_TYPED_PRODUCTION_AND_SIX_TRUE_PRIOR58_WHOLE_SOURCE_PROVIDER_BINDINGS_PASS',actual_candidate=head,actual_parent=PARENT,actual_reviewed_production_source=REVIEWED,actual_source_only_observer=emission,production_files=files,unchanged_constitutive_numerical_owner_files=review['unchanged_constitutive_numerical_and_calendar_owner_modules'],source_only_predecessor_contexts=6,platform_scope='Actual Windows O2 prior58 provider bytes; new59 has separate fresh Windows/Ubuntu O0/O2 qualification',new59_calendars_native_timing_and_constitutive_qualification_inherited=False,new59_B_requires_own_dual_host_raw_science=True,old_frozen_owner_executed=False,old_SOURCE_BUILD_checkpoint_or_HEAD_rebound=False,new_physical_store=False,tolerance_relaxed=False,excluded_tillage9_model_selections=0,compiler_executions=0,model_executions=0,canonical_admission=False)
