"""Bind reviewed58 production and actual37 predecessor source preservations."""
from pathlib import Path
import ast,hashlib,subprocess
PARENT='e3ec4954002fdb4e2e33f6315ccd156981a76cdf'
REVIEWED='fee14e1c242935f31895b93994a4dcfd45a3da26'
EMISSION_SOURCE='42ccc8ca703f001e588fa4b2574b988f3404bf5e'
PROGRAM_FILES={'app/hybrid_water/'+v for v in ['cde_clock_output.py','cde_interval_output.py','coefficient57_process.py','coefficient58_calendar.py','coefficient58_cde_source.py','coefficient58_original_cde_parent.py','coefficient58_water_clock.py','daily_coupling.py','daily_host.py','experimental_project.py','external_coefficients55.py','groundwater_cde_clock_source_guard.py','groundwater_cde_interval.py','ordinary_pond_source_guard.py']}|{'tools/solute/run_water.py'}
H=lambda b:hashlib.sha256(b).hexdigest()
def audit(prior23,prior14,review,repository=None):
 R=Path(repository) if repository is not None else Path(__file__).resolve().parents[2];g=lambda *a:subprocess.check_output(['git',*a],cwd=R);head=g('rev-parse','HEAD').decode().strip()
 assert set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==PROGRAM_FILES
 assert review['actual_candidate']==EMISSION_SOURCE and review['actual_parent']==PARENT and review['actual_reviewed_production_source']==REVIEWED and set(review['production_files'])==PROGRAM_FILES
 funcs=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 files={}
 for name in sorted(PROGRAM_FILES):
  raw=g('cat-file','blob','HEAD:'+name);assert raw==g('cat-file','blob',REVIEWED+':'+name) and H(raw)==review['production_files'][name]['sha256'];new=funcs(raw);expected=review['production_files'][name]['typed_delta']
  if expected.get('new_module'):assert subprocess.run(['git','cat-file','-e',PARENT+':'+name],cwd=R,capture_output=True).returncode!=0
  else:
   old=funcs(g('cat-file','blob',PARENT+':'+name));assert expected==dict(new_functions=sorted(new.keys()-old.keys()),removed_functions=sorted(old.keys()-new.keys()),changed_functions=sorted(k for k in old.keys()&new.keys() if old[k]!=new[k]))
  files[name]=dict(sha256=H(raw),typed_delta=expected)
 for name,digest in review['unchanged_constitutive_numerical_and_calendar_owner_modules'].items():assert H(g('cat-file','blob','HEAD:'+name))==digest and g('cat-file','blob','HEAD:'+name)==g('cat-file','blob',PARENT+':'+name)
 assert prior23['status']=='CURRENT57_FOURTEEN_WATER55_AND_NINE_CDE56_WHOLE_SOURCE_PROVIDER_BYTES_PRESERVED_PASS' and prior23['actual_current_source']==EMISSION_SOURCE and len(prior23['contexts'])==23 and not prior23['blocked_calls']
 assert prior14['status']=='CURRENT58_ALL_FOURTEEN_TRUE_CURRENT57_WHOLE_GENERATED_SOURCE_PROVIDER_OBJECT_INPUT_POLICY_IDENTITIES_PRESERVED_PASS' and prior14['actual_candidate']==EMISSION_SOURCE and len(prior14['contexts'])==14 and not prior14['blocked_calls']
 for value in (prior23,prior14):assert value['compiler_executions']==value['model_executions']==0 and not value['old_frozen_owner_executed']
 for row in prior23['contexts']:assert row['all_generated_source_and_unreplaced_provider_bytes_exact'] and row['actual_current_emission']['actual_head']==EMISSION_SOURCE
 for row in prior14['contexts']:assert row['all_original_generated_source_and_provider_objects_exact'] and row['actual_source_only_emission']['actual_head']==EMISSION_SOURCE and row['original_data'] in ('1cd245f8b74cf285f5805b6957cf59496ae7fd86','e63239b819b8a428114579ae780d8ac74534d5cd')
 assert sum(v['original_data']=='e63239b819b8a428114579ae780d8ac74534d5cd' for v in prior14['contexts'])==4 and g('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT58_REVIEWED_TYPED_PRODUCTION_AND37_TRUE_PRIOR_WHOLE_SOURCE_PROVIDER_BINDINGS_PASS',actual_candidate=head,actual_parent=PARENT,actual_reviewed_production_source=REVIEWED,actual_source_only_observer=EMISSION_SOURCE,production_files=files,unchanged_constitutive_numerical_owner_files=review['unchanged_constitutive_numerical_and_calendar_owner_modules'],source_only_predecessor_contexts=37,platform_scope='Windows O0/O2 actual predecessor provider objects; no claim of unexecuted Linux predecessor object re-emission',new58_calendars_native_timing_and_constitutive_qualification_inherited=False,new58_B_C_requires_own_dual_host_raw_science=True,old_frozen_owner_executed=False,old_SOURCE_BUILD_checkpoint_or_HEAD_rebound=False,new_physical_store=False,tolerance_relaxed=False,excluded_tillage9_model_selections=0,compiler_executions=0,model_executions=0,canonical_admission=False)
