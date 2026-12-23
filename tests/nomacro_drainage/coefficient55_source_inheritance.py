"""Reviewed coefficient55 dispatch/inverse; original equations outside dK intact.

This verifies the current source, not a projected HEAD or an old frozen owner.
Scientific qualification and actual C/S/M admission remain separate authorities.
"""
from pathlib import Path
import ast,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
PARENT='1fe792db48772b4598e13a98a4fd9d12f5446a96'
REVIEWED='5cad172ca00766e9fe9b352c04a1c983668fc4eb'
EXPECTED={
 'app/hybrid_water/daily_coupling.py':{'validate_bundle','CoupledDailyColumn'},
 'app/hybrid_water/daily_host.py':{'build'},
 'app/hybrid_water/experimental_project.py':{'load','auxiliary_magic','inspect'},
 'app/hybrid_water/implicit_conductivity.py':{'selection'},
 'app/hybrid_water/implicit_groundwater_state.py':{'validate_candidate','enabled'},
 'app/hybrid_water/ordinary_pond_source_guard.py':{'validate'},
 'app/hybrid_water/original_output.py':{'magic','selection'},
 'app/hybrid_water/ria12_detailed_weather.py':{'owner'},
 'tools/solute/run_water.py':{'main'},
}
NEW={'app/hybrid_water/'+name for name in ['coefficient55_affine_polish.py','coefficient55_groundwater_reader_bridge.py','coefficient55_polish_source_bridge.py','coefficient55_water_polish.py','external_coefficients55.py']}
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)
functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def audit():
 head=git('rev-parse','HEAD').decode().strip();paths=set(EXPECTED)|NEW
 changed=set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines());assert changed==paths,('Unreviewed program delta',changed^paths)
 observed={}
 for name in sorted(paths):
  raw=git('show','HEAD:'+name);assert raw==git('show',REVIEWED+':'+name),'Changed reviewed coefficient55 program: '+name
  if name in EXPECTED:
   old,new=functions(git('show',PARENT+':'+name)),functions(raw);assert old.keys()==new.keys() and {key for key in old if old[key]!=new[key]}==EXPECTED[name]
  observed[name]=dict(sha256=H(raw),changed_top_level_functions_or_classes=sorted(EXPECTED.get(name,set())))
 for name in ['weather_root_state.py','implicit_conductivity_retry.py','implicit_finite_newton.py','active_tillage43.py']:
  path='app/hybrid_water/'+name;assert git('show','HEAD:'+path)==git('show',PARENT+':'+path)
 # Actual immutable original source bytes, plus a whole-module inverse outside
 # the one corrected derivative function. WC/capacity/K do not change.
 raw=git('show','HEAD:reference/swap-4.3.1/source-archives/SWAP.ZIP');assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
 sys.path.insert(0,str(R/'app/hybrid_water'));import external_coefficients55 as owner
 from importlib.util import spec_from_file_location,module_from_spec
 sys.path.insert(0,str(R/'tools/vq'))
 spec=spec_from_file_location('coefficient55_original_branch_selector',R/'tools/vq/b0_source_runner.py');selector=module_from_spec(spec);sys.modules[spec.name]=selector;spec.loader.exec_module(selector)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:original=selector.select_dec_branches(z.read('SWAP/MOD_MvG_functions.f90').decode('cp1252')).encode('cp1252')
 assert H(original)==owner.ORIGINAL_MVG_SHA256;corrected=owner.derivative_source(original)
 begin=b'      real(8) function dhconduc ';end=b'      end function dhconduc'
 def outside(body):
  first=body.index(begin);last=body.index(end,first)+len(end);return body[:first],body[last:]
 assert outside(original)==outside(corrected)
 from coefficient55_water_polish import retained_parent,source as constant_source,PARENT_LF_SHA256
 from coefficient55_affine_polish import source as affine_source
 parent=retained_parent();assert H(parent.encode('cp1252'))==PARENT_LF_SHA256
 strict='if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
 assert all(text.count(strict)==1 for text in [parent,constant_source(parent),affine_source(parent)])
 assert git('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT_REVIEWED_COEFFICIENT55_TYPED_DISPATCH_ORIGINAL_EQUATION_INVERSE_FINITE_RETRY_AND_STRICT_WATER_GUARDS_PASS',actual_head=head,actual_parent=PARENT,actual_reviewed_program=REVIEWED,actual_program_files=observed,unchanged_original_WC_capacity_K_and_all_other_module_bytes=True,only_original_external_derivative_dispatch_corrected=True,unchanged_original_root_emitter_and_existing_retry_providers=True,unchanged_tillage_user_scope_exclusion=True,original_strict_day_guard_retained_in_both_new_policies=True,old_frozen_owner_executed=False,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
 q=audit();Path(sys.argv[1]).write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
