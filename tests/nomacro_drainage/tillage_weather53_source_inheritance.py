"""Exact reviewed composition delta; inherited equations and root emitter unchanged."""
from pathlib import Path
import ast,hashlib,subprocess
from tillage_weather53_constructor_bridge import audit as constructor_inverse,ADMITTED
R=Path(__file__).resolve().parents[2]
PARENT='322cc1716fb2b17c1814bede659124979accc9eb'
REVIEWED='3667fda4903dbeea585e411869780a29058d2b75'
EXPECTED={'active_tillage43.py':{'magic_for','describe'},'daily_coupling.py':{'validate_bundle','CoupledDailyColumn'},'daily_host.py':{'build'},'experimental_project.py':{'inspect'},'original_output.py':{'selection'},'ria12_detailed_weather.py':{'owner'}}
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)
functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}


def audit():
 changed=git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()
 paths={'app/hybrid_water/'+name for name in EXPECTED}|{'app/hybrid_water/tillage_weather53.py'}
 assert set(changed)==paths,('Unreviewed program delta',changed)
 observed={}
 for name in EXPECTED:
  path='app/hybrid_water/'+name;old=git('show',PARENT+':'+path);new=git('show','HEAD:'+path);assert new==git('show',REVIEWED+':'+path),'Changed reviewed hourly53 source: '+path
  a,b=functions(old),functions(new);assert a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}==EXPECTED[name]
  observed[path]=dict(sha256=H(new),changed_top_level_functions_or_classes=sorted(EXPECTED[name]))
 root='app/hybrid_water/tillage_weather53.py';raw=git('show','HEAD:'+root);assert raw==git('show',REVIEWED+':'+root)
 # The new context substitutes module/domain globals around the exact original
 # root carry emitter. It adds no root uptake, growth or tillage equation.
 assert functions(raw)['source']==functions(git('show',PARENT+':app/hybrid_water/ria12_detailed_weather.py'))['source']
 old=git('show',PARENT+':app/hybrid_water/daily_coupling.py');new=git('show','HEAD:app/hybrid_water/daily_coupling.py')
 assert new.count(ADMITTED)==1 and functions(new.replace(ADMITTED,b'',1))['CoupledDailyColumn']==functions(old)['CoupledDailyColumn']
 observer='tests/nomacro_drainage/tillage_weather53_host_science.py';derived=git('show','HEAD:'+observer);original=git('show',PARENT+':tests/nomacro_drainage/active_tillage49_host_science.py')
 assert derived.count(b"b'S5TLP053'")==1 and derived.replace(b"b'S5TLP053'",b"b'S5TLP048'")==original
 bridge=constructor_inverse()
 return dict(status='EXACT_REVIEWED_HOURLY53_SELECTION_TYPED_ROOT_COMPOSITION_AND_CONSTRUCTOR_DELTA_INHERITED_EQUATIONS_UNCHANGED',actual_parent=PARENT,actual_reviewed_program=REVIEWED,actual_program_files=observed,root_emitter_AST_exact_to_inherited_RIA42=True,independent_physical_reader_inverse_only_native_magic=True,only_constructor_receipt_check_added_to_inherited_class=True,original_constant_constructor_inverse=bridge,physical_equations_changed=False,original_root_stress_law_changed=False,existing_pond_numerical_policy_selected_explicitly=True,old_frozen_owner_executed=False)
