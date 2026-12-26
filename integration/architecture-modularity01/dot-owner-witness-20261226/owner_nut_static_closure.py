from pathlib import Path
import base64,tarfile,io,re,json,hashlib,subprocess,sys
from collections import Counter
if len(sys.argv)!=4: raise SystemExit('usage: owner_nut_static_closure.py BASELINE_CHECKOUT CANDIDATE_CHECKOUT OUTPUT_JSON')
BASE=Path(sys.argv[1]).resolve(); CAND=Path(sys.argv[2]).resolve(); OUT=Path(sys.argv[3])
module_strict=re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)',re.I|re.M)
use_strict=re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)',re.I|re.M)
module_legacy=re.compile(r'^\s*module\s+(\w+)\s*$',re.I|re.M)
use_legacy=re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?(\w+)',re.I|re.M)
intrinsic_legacy={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','omp_lib'}
intrinsic_strict=intrinsic_legacy|{'ieee_features'}
archives='integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64'
sha=lambda x:hashlib.sha256(x).hexdigest()
def read(root,path):return (root/path).read_bytes()
def blob(root,path):return subprocess.check_output(['git','rev-parse','HEAD:'+path],cwd=root,text=True).strip()
def fixture_texture(reactive=False):
 return ('module MOD_texture_orgmat\n use iso_fortran_env,only:real64\n real(real64)::bdens(1)\nend module\n'+('subroutine swap_error(a,b)\n character(*),intent(in)::a,b\n print *,a,b\n error stop 1\nend subroutine\n' if reactive else 'subroutine swap_error(origin,message)\n character(*),intent(in)::origin,message\n print *,origin,message\n error stop 1\nend subroutine\n')).encode()
def run(root):
 rawroot={p.relative_to(root).as_posix():p.read_bytes() for p in (root/'src').rglob('*.f90')}
 with tarfile.open(fileobj=io.BytesIO(base64.b64decode(read(root,archives)))) as a:
  old={n:a.extractfile('SWAP/'+n).read() for n in ('wofost_soil_declarations.f90','wofost_soil_amendments.f90','wofost_soil_cropresidues.f90','wofost_soil_orgmatn.f90','wofost_soil_rateconstants.f90','wofost_soil_watern.f90','management_soil.f90','wofost_soil_parameters.f90')}
 def resolve(drivers,generated,regex_m,regex_u,intrinsics,strict,includes=None,explicit=(),generated_last=(),append=()):
  source=dict(rawroot);source.update(generated);source.update({d:read(root,d) for d in drivers});providers={}
  provider_paths=(sorted(rawroot) if strict else list(rawroot))+list(generated_last)
  for p in provider_paths:
   for name in regex_m.findall(source[p].decode()):
    n=name.lower()
    if strict and n in providers and providers[n]!=p:raise ValueError('duplicate provider '+n)
    providers[n]=p
  active=set();seen=set();ordered=[]
  def visit(p):
   if p in seen:return
   if p in active:raise ValueError('module cycle '+p)
   active.add(p);src=source[p].decode()
   if strict:
    if re.search(r'^\s*(?:#|submodule\b)',src,re.I|re.M):raise ValueError('unregistered preprocess '+p)
    for inc in re.findall(r"^\s*include\s+['\"]([^'\"]+)['\"]",src,re.I|re.M):
     if inc not in includes:raise ValueError('unregistered include '+inc)
     src+='\n'+read(root,includes[inc]).decode()
   names=[n.lower() for n in regex_u.findall(src)]
   if strict:names=sorted(set(names)-intrinsics)
   for name in names:
    if name in intrinsics:continue
    if name not in providers:raise ValueError('unresolved '+name+' from '+p)
    if providers[name]!=p:visit(providers[name])
   active.remove(p);seen.add(p);ordered.append(p)
  for d in drivers:visit(d)
  for p in explicit:visit(p)
  ordered=[p for p in ordered if p not in drivers]+list(append)
  return {'production_provider_paths':[p for p in ordered if p.startswith('src/')], 'ordered_compile_inputs':[{'path':p,'blob':blob(root,p) if not p.startswith('@') else None,'sha256':sha(source[p])} for p in ordered], 'drivers':[{ 'path':d,'blob':blob(root,d)} for d in drivers]}
 # Source-bound original B112 runner logic, no compile/link/native execution.
 b112=resolve(['tests/nut-crop/test_b112_retained_split.f90','tests/nut-crop/test_b112_retained_day.f90'],{},module_strict,use_strict,intrinsic_strict,True,{'crop_fixture.inc':'tests/nut-crop/crop_fixture.inc','material_fixture.inc':'tests/nut-material/material_fixture.inc'})
 b112['runner_inputs']={p:blob(root,p) for p in ('tests/nut-crop/run_b112_retained.py','tests/support/augment_bartholomeus_backend_sources.py','tests/nut-crop/crop_fixture.inc','tests/nut-material/material_fixture.inc')}
 # Original process mode uses only one driver and explicit texture/declaration providers.
 matgen={'@texture_fixture.f90':fixture_texture(),'@wofost_soil_declarations.f90':old['wofost_soil_declarations.f90'],'@wofost_soil_amendments.f90':old['wofost_soil_amendments.f90'],'@wofost_soil_cropresidues.f90':old['wofost_soil_cropresidues.f90']}
 mat=resolve(['tests/nut-material/test_material_addition.f90'],matgen,module_legacy,use_legacy,intrinsic_legacy,False,explicit=('@texture_fixture.f90','@wofost_soil_declarations.f90'),generated_last=('@texture_fixture.f90','@wofost_soil_declarations.f90'),append=('@wofost_soil_amendments.f90','@wofost_soil_cropresidues.f90'))
 mat['runner_inputs']={p:blob(root,p) for p in ('tests/nut-material/run_material.py','tests/nut-crop/crop_fixture.inc','tests/nut-material/material_fixture.inc',archives)}
 # Original --direct mode: exact stub text transform, corrected legacy orgmatn literal reference.
 stub=read(root,'tests/modularity/low_air_consistent_grid_stubs.f90').decode().replace('[-0.25d0, -0.75d0, -1.50d0, -2.50d0]','[-2.5d0, -7.5d0, -15d0, -25d0]').replace('[0.50d0, 0.50d0, 1.00d0, 1.00d0]','[5d0, 5d0, 10d0, 10d0]').replace('[0.25d0, 0.50d0, 0.75d0, 1.0d0, 0.50d0]','[2.5d0, 5d0, 7.5d0, 10d0, 5d0]')
 stub=stub[:stub.index('subroutine swap_error(origin, message)')].encode()
 target=b'NFracFOM(fn) - AsfaFOM_Bio(fn) * NFracBio - AsfaFOM_Bio(fn) * NFracBio'; replacement=b'NFracFOM(fn) - AsfaFOM_Bio(fn) * NFracBio - AsfaFOM_Hum(fn) * NFracHum'
 assert old['wofost_soil_orgmatn.f90'].count(target)==1
 reactgen={'@oracle_fixture.f90':fixture_texture(True),'@wofost_soil_declarations.f90':old['wofost_soil_declarations.f90'],'@reactive_grid_stubs.f90':stub,'@wofost_soil_orgmatn.f90':old['wofost_soil_orgmatn.f90'].replace(target,replacement),'@wofost_soil_rateconstants.f90':old['wofost_soil_rateconstants.f90'],'@wofost_soil_watern.f90':old['wofost_soil_watern.f90']}
 # Reactive's explicit fixture/declaration are appended only if absent, not recursively visited, as in original.
 react=resolve(['tests/nut-reactive/test_reactive_owner.f90'],reactgen,module_legacy,use_legacy,intrinsic_legacy,False,generated_last=('@oracle_fixture.f90','@wofost_soil_declarations.f90','@reactive_grid_stubs.f90'))
 already={x['path'] for x in react['ordered_compile_inputs']}
 for p in ('@oracle_fixture.f90','@wofost_soil_declarations.f90','@wofost_soil_orgmatn.f90','@wofost_soil_rateconstants.f90','@wofost_soil_watern.f90'):
  if p not in already:react['ordered_compile_inputs'].append({'path':p,'blob':None,'sha256':sha(reactgen[p])})
 react['restart_publish_c_link_required']=any(b'swap5_restart_publish' in (reactgen[p] if p.startswith('@') else rawroot.get(p,b'')) for p in [x['path'] for x in react['ordered_compile_inputs']])
 react['runner_inputs']={p:blob(root,p) for p in ('tests/nut-reactive/run_reactive.py','tests/nut-reactive/test_organic_reference.f90','tests/modularity/low_air_consistent_grid_stubs.f90','tests/nut-reactive/reactive_oracle.inc',archives)}
 return {'B112_retained':b112,'material_process':mat,'reactive_direct':react}
b,c=run(BASE),run(CAND)
res={'status':'STATIC_SOURCE_CLOSURE_ONLY_NO_NATIVE_RUN','baseline':'a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5','candidate':'c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce','selection_tree':'698d3a1f9e71726da27f74186cafb577e4b48036','lanes':{}}
for k in b:
 x,y=b[k],c[k];xb={i['path']:i for i in x['ordered_compile_inputs']};yb={i['path']:i for i in y['ordered_compile_inputs']}; common=set(xb)&set(yb);diff=sorted(p for p in common if xb[p]!=yb[p]);runner=sorted(i for i in x['runner_inputs'] if x['runner_inputs'][i]!=y['runner_inputs'][i]);
 res['lanes'][k]={'baseline_production_providers':len(x['production_provider_paths']),'candidate_production_providers':len(y['production_provider_paths']),'added':sorted(set(yb)-set(xb)),'removed':sorted(set(xb)-set(yb)),'changed':diff,'changed_runner_inputs':runner,'same_ordered_compile_inputs':x['ordered_compile_inputs']==y['ordered_compile_inputs'],'same_driver_blobs':x['drivers']==y['drivers'],'baseline':x,'candidate':y}
 print(k,{z:v for z,v in res['lanes'][k].items() if z not in ('baseline','candidate')})
import ast
def constants(root):
 return {n.targets[0].id:ast.dump(n.value,include_attributes=False) for n in ast.parse((root/'tests/support/augment_bartholomeus_backend_sources.py').read_text()).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('MODULE_RE','USE_RE','INTRINSICS')}
res['B112_imported_resolver_constants_ast_identical']=constants(BASE)==constants(CAND)
res['scope_limit']='Independent static reconstruction of original three focused compile closures; no compiler/link/native run, no historical receipt inheritance, no full coupled/joint nutrient route.'
OUT.write_text(json.dumps(res,indent=2)+'\n')
