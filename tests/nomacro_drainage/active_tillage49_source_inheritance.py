"""Exact validation-only program delta from the genuine48 canonical source."""
from pathlib import Path
import ast,hashlib,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='2bac2eb673ce830d43f5fe51b58d28ad52b0274e'
H=lambda b:hashlib.sha256(b).hexdigest()

def audit():
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip()
 paths=git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines()
 assert set(paths)=={'app/hybrid_water/active_tillage43.py','app/hybrid_water/active_tillage49_depths.py'}
 path='app/hybrid_water/active_tillage43.py';before=git('show',PARENT+':'+path).decode();after=git('show',head+':'+path).decode()
 start=before.index("    grid=table(text,'ISUBLAY');depth=0.0;horizon_bottoms={}")
 end=before.index("    row_types=[int(v['ITYPE_TILLAGE']) for v in types]",start)
 replacement="    from active_tillage49_depths import depths\n    affected=depths(table(text,'ISUBLAY'),events)['maximum_horizon']\n"
 assert before[:start]+replacement+before[end:]==after
 definitions=lambda body:{n.name:ast.get_source_segment(body,n) for n in ast.parse(body).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 old,new=definitions(before),definitions(after);assert set(old)==set(new)
 assert [name for name in old if old[name]!=new[name]]==['describe']
 helper=git('show',head+':app/hybrid_water/active_tillage49_depths.py').decode();nodes=ast.parse(helper).body
 assert all(isinstance(n,(ast.Expr,ast.Import,ast.FunctionDef)) for n in nodes)
 assert [n.name for n in nodes if isinstance(n,ast.FunctionDef)]==['depths']
 assert [n.names[0].name for n in nodes if isinstance(n,ast.Import)]==['math']
 assert not git('diff','--name-only','7af4d6ffd6afde21c8dcb4bec4ff4e942be36464',head,'--','app','src','tools','reference')
 return dict(status='LITERAL_READER_GUARD_ONLY_PHYSICAL_EMISSION_NATIVE_COUPLING_AND_ALL_NONSELECTED_PROGRAM_DEFINITIONS_UNCHANGED',actual_parent=PARENT,actual_current_source=head,only_existing_changed_definition='describe',complete_other_tillage_definitions_literal_exact=len(old)-1,whole_existing_module_literal_inverse_outside_reader_guard=True,all_other_App_src_tools_reference_indexed_blobs_exact=True,all_program_dependencies_since_original_installed_reader_witness_exact=True,new_helper_imports_only_math=True,source_sha256=dict(original_reader=H(before.encode()),current_reader=H(after.encode()),current_helper=H(helper.encode())),old_full_periods_selected=0,compiler_executions=0,model_executions=0,prior_SOURCE_BUILD_or_native_rebound=False,prior_scientific_observations_recomputed=False)
