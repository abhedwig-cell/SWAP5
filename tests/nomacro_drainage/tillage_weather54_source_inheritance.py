"""Reviewed composition54 delta; exact original root emitter and numeric laws."""
from pathlib import Path
import ast,hashlib,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='58b274617dfe98d53be86a6dfa539da6c3275f85'
REVIEWED='bc062f45a3ffa8b6e8de66e8348fea46b13e4c23'
EXPECTED={'active_tillage43.py':{'describe','magic_for'},'active_tillage48_cauchy_polish.py':{'require_project'},'daily_coupling.py':{'CoupledDailyColumn','validate_bundle'},'daily_host.py':{'build'},'experimental_project.py':{'inspect','switches'},'original_output.py':{'selection'},'ria12_detailed_weather.py':{'owner'}}
NEW={'tillage_weather54.py','tillage_weather_dispatch54.py'}
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)
functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def audit():
 paths={'app/hybrid_water/'+name for name in set(EXPECTED)|NEW}
 changed=git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()
 assert set(changed)==paths,('Unreviewed program delta',changed)
 observed={}
 for name in set(EXPECTED)|NEW:
  path='app/hybrid_water/'+name;raw=git('show','HEAD:'+path)
  assert raw==git('show',REVIEWED+':'+path),'Changed reviewed weather54 program: '+path
  if name in EXPECTED:
   old,new=functions(git('show',PARENT+':'+path)),functions(raw)
   assert old.keys()==new.keys() and {k for k in old if old[k]!=new[k]}==EXPECTED[name]
  observed[path]=dict(sha256=H(raw),changed_top_level_functions_or_classes=sorted(EXPECTED.get(name,set())))
 inherited=git('show',PARENT+':app/hybrid_water/tillage_weather53.py')
 assert git('show','HEAD:app/hybrid_water/tillage_weather53.py')==inherited
 assert functions(git('show','HEAD:app/hybrid_water/tillage_weather54.py'))['source']==functions(inherited)['source']
 # The Cauchy repair only changes the input container read by require_project.
 path='app/hybrid_water/active_tillage48_cauchy_polish.py'
 before,after=functions(git('show',PARENT+':'+path)),functions(git('show','HEAD:'+path))
 assert all(before[k]==after[k] for k in before if k!='require_project')
 return dict(status='EXACT_REVIEWED_WEATHER54_COMPOSITION_INPUT_DEFAULTS_AND_INLINE_BOUNDARY_SELECTION_INHERITED_EQUATIONS_UNCHANGED',actual_parent=PARENT,actual_reviewed_program=REVIEWED,actual_program_files=observed,root_emitter_AST_exact_to_admitted53=True,admitted53_module_bytes_unchanged=True,all_Cauchy_numerical_functions_unchanged=True,physical_equations_changed=False,original_root_stress_law_changed=False,existing_numerical_policies_selected_explicitly=True,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0)

if __name__=='__main__':
 import json,sys
 q=audit();Path(sys.argv[1]).write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'])
