"""Selected thermal reader/witness only; original numerical renderer evidence retained."""
from pathlib import Path
import ast,hashlib,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='7292fd16383dbcee11486167006eb3e21c723d92'
REVIEWED='8ee059d6a006f5cdb03df4c26224bf832ddc3caf'
PATH='app/hybrid_water/active_tillage43.py'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R)
def audit():
 changed=git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()
 assert changed==[PATH],('Unreviewed program delta',changed)
 old=git('show',PARENT+':'+PATH);reviewed=git('show',REVIEWED+':'+PATH);current=git('show','HEAD:'+PATH)
 assert current==reviewed,'Changed reviewed thermal input selection or read-only witness'
 functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 a,b=functions(old),functions(current);assert a.keys()==b.keys()
 assert {k for k in a if a[k]!=b[k]}=={'describe','source'}
 return dict(status='ONLY_REVIEWED_TILLAGE_SELECTION_AND_CONDITIONAL_THERMAL_WITNESS_CHANGED',actual_parent=PARENT,reviewed_program_source=REVIEWED,actual_program_sha256=H(current),changed_program_files=changed,changed_functions=['describe','source'],physical_equations_changed=False,native_format_changed=False,old_frozen_owner_executed=False)
