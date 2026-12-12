"""Literal input-selection delta; preserve every physical/native renderer byte."""
from pathlib import Path
import ast,hashlib,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='a9bd0da1098b3c5641934bd768ae6ebbca499db9'
IMPLEMENTED='baf1c4e57ca96ba2643dbdf33c07ae13621e3aab'
H=lambda raw:hashlib.sha256(raw).hexdigest()


def audit():
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip()
 selected={'app/hybrid_water/active_tillage43.py':'describe','app/hybrid_water/prescribed_head_flux_boundary.py':'selection'}
 assert set(git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines())==set(selected)
 results=[]
 for path,function in selected.items():
  before_raw=git('show',PARENT+':'+path);after_raw=git('show',head+':'+path)
  assert after_raw==git('show',IMPLEMENTED+':'+path),'Changed reviewed input-unit implementation: '+path
  before,after=before_raw.decode(),after_raw.decode()
  definitions=lambda text:{n.name:n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  old,new=definitions(before),definitions(after);assert set(old)==set(new)
  segment=lambda text,node:ast.get_source_segment(text,node)
  changed=[name for name in old if segment(before,old[name])!=segment(after,new[name])];assert changed==[function]
  a,b=old[function],new[function];left=before.splitlines(keepends=True);right=after.splitlines(keepends=True)
  assert left[:a.lineno-1]==right[:b.lineno-1] and left[a.end_lineno:]==right[b.end_lineno:]
  assert ast.dump(a.args)==ast.dump(b.args),'Changed selector interface'
  results.append(dict(path=path,only_changed_definition=function,original_sha256=H(before_raw),current_sha256=H(after_raw),all_other_definitions_literal_exact=len(old)-1,whole_module_outside_selected_function_literal_exact=True))
 return dict(status='LITERAL_TWO_INPUT_SELECTION_FUNCTION_DELTA_ALL_PHYSICAL_NATIVE_AND_NONSELECTED_DEFINITIONS_UNCHANGED',actual_parent=PARENT,actual_current_source=head,reviewed_implementation=IMPLEMENTED,files=results,all_other_App_src_tools_reference_indexed_blobs_exact=True,new_native_state=False,physical_equations_or_tolerances_changed=False,original_SOURCE_BUILD_or_native_rebound=False,model_executions=0,compiler_executions=0)
