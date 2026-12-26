import sys,json,hashlib,subprocess,re,importlib,traceback
from pathlib import Path
if len(sys.argv)!=5: raise SystemExit('usage: script CHECKOUT EXISTING_V1_V7_OUTPUT NEW_V8_V9_OUTPUT RESULT_JSON')
root=Path(sys.argv[1]).resolve();old=Path(sys.argv[2]).resolve();new=Path(sys.argv[3]).resolve();dest=Path(sys.argv[4]).resolve()
assert not new.exists();new.mkdir(parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=root,text=True).strip()
assert not git('diff','HEAD');assert not git('ls-files','--others','--exclude-standard')
head=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}')
assert {'a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5':'b63f6928d78b9df6a4939fab7758e600b0ea8117','c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce':'ba27df278408b3adfa9938a75c9a95f8abbb6966'}[head]==tree
sys.path.insert(0,str(root/'tests/dataqual15'))
res={'scope':'STATIC_REMAINING_ORIGINAL_COMPONENT_INPUTS_NO_COMPILER_NO_NATIVE','head':head,'tree':tree,'render':{},'lanes':{}}
shadow={}
for n in (3,4,7):
 p=old/('V'+str(n));r=json.loads((p/'MODEL.json').read_text());shadow[n]={root/k:p/k for k in r['rendered_sources_sha256']};assert all(sha(shadow[n][root/k])==h for k,h in r['rendered_sources_sha256'].items())
for n,mod in ((8,'build_joint_pore_volume_candidate'),(9,'build_joint_upper_support_candidate')):
 try:
  module=importlib.import_module(mod);p=new/('V'+str(n));p.mkdir();sh=module.render(p);assert all(x.is_relative_to(root) and y.is_relative_to(p) for x,y in sh.items());r=json.loads((p/'MODEL.json').read_text());assert all(sha(sh[root/k])==h for k,h in r['rendered_sources_sha256'].items());shadow[n]=sh
  res['render'][str(n)]={'status':'RENDERED_STATIC_ONLY','paths':{k:dict(hash=h,original_blob=git('rev-parse','HEAD:'+k))for k,h in r['rendered_sources_sha256'].items()}}
 except Exception as e:
  res['render'][str(n)]={'status':'STATIC_RENDER_REFUSED','exception':type(e).__name__,'message':str(e),'frames':[{'file':Path(f.filename).name,'line':f.lineno,'function':f.name,'source':f.line}for f in traceback.extract_tb(e.__traceback__)]};break
for n in (8,9):print('V'+str(n),res['render'].get(str(n),{'status':'NOT_ATTEMPTED'})['status'])
# Actual original current-view module scanner, source shadow overrides, no compile.
MOD=re.compile(r'^\s*module\s+(\w+)\s*$',re.M|re.I);USE=re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?(\w+)',re.M|re.I);intrinsics={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','omp_lib'}
def effective(source,sh):
 rev={y:x for x,y in sh.items()};original=rev.get(source,source);p=original.relative_to(root).as_posix();return {'path':p,'selection':'shadow' if source in rev else 'direct','sha256':sha(source)}
def closure(n,driver):
 if n not in shadow:return {'status':'NOT_RESOLVED_RENDER_REFUSED'}
 sh=shadow[n];mapping={}
 for original in (root/'src').rglob('*.f90'):
  source=sh.get(original,original)
  for name in MOD.findall(source.read_text()):mapping[name.lower()]=source
 ordered=[];seen=set()
 def visit(source):
  if source in seen:return
  seen.add(source)
  for name in USE.findall(source.read_text()):
   name=name.lower()
   if name not in intrinsics:visit(mapping[name])
  ordered.append(source)
 try:
  visit(root/'tests/dataqual15'/driver)
  return {'status':'STATIC_CLOSURE','ordered_inputs':[effective(p,sh)for p in ordered]}
 except Exception as e:
  return {'status':'STATIC_CLOSURE_REFUSED','exception':type(e).__name__,'message':str(e)}
for label,n,driver in [('current_view',3,'joint_current_view_driver.f90'),('positive_pond',7,'joint_positive_pond_driver.f90'),('pore_volume',8,'joint_pore_volume_driver.f90'),('upper_support',9,'joint_upper_support_driver.f90')]:res['lanes'][label]=closure(n,driver)
def explicit(ps,sh=None):
 sh=sh or {};return {'status':'STATIC_CLOSURE','ordered_inputs':[effective(sh.get(root/p,root/p),sh)for p in ps]}
res['lanes']['source_callback']=explicit(['src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_b110_source_sink_provider.f90','tests/dataqual15/joint_source_callback_driver.f90'],shadow[4])
res['lanes']['empty_pocket']=explicit(['src/runtime/mod_macropore_continuation_state.f90','src/process/macropore/mod_ppa_wu05a5_top_partition.f90','src/process/macropore/mod_ppa_wu05a5_multi_domain_process.f90','src/process/macropore/mod_macropore_standard_storage.f90','src/process/macropore/mod_ppa_wu05a6_vertical_flux_reconstruction.f90','tests/dataqual15/empty_pocket_driver.f90'])
res['lanes']['limiter_ratio']=explicit(['src/process/macropore/mod_ppa_wu05a6_top_inflow_limiter.f90','tests/dataqual15/limiter_ratio_actual_request.txt','tests/dataqual15/limiter_ratio_driver.f90','tests/nut-sol/test_dataqual07_storage_bounds.f90'])
w='src/runtime/mod_interception_source_window_runtime.f90'
res['lanes']['source_event']=explicit([w,'tests/dataqual15/source_event_endpoint_driver.f90','tests/dataqual15/source_event_phase_driver.F90','src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_b110_default_mvg_provider.f90','src/process/mod_restricted_surface_evaporation.f90','src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/crop/mod_crop_root_uptake_input_contract.f90','src/process/mod_rutter_interception_process.f90','src/process/mod_rutter_event_integrator.f90','src/runtime/mod_rutter_source_window_processor.f90','src/runtime/mod_fmr_rutter_output_application_binding.f90','src/runtime/mod_fmr_rutter_source_window_application.f90','tests/fpm/test_f_mig431_int13_rutter_source_window.f90'])
# Original default source-event workflow does not select --legacy-phase-source and does NOT read current main_water.
res['source_event_default_current_main_water_read']=False
ps=['tests/dataqual15/run_joint_current_view_contract.py','tests/dataqual15/run_joint_source_callback_contract.py','tests/dataqual15/run_empty_pocket_contract.py','tests/dataqual15/run_limiter_ratio_contracts.py','tests/dataqual15/run_source_event_contracts.py','tests/dataqual15/build_joint_pore_volume_candidate.py','tests/dataqual15/build_joint_upper_support_candidate.py','tests/dataqual15/joint_pore_volume_projection.inc']
res['runner_inputs']={p:dict(blob=git('rev-parse','HEAD:'+p),sha256=sha(root/p))for p in ps}
for k,v in res['lanes'].items():print(k,v['status'],len(v.get('ordered_inputs',[])))
assert not git('diff','HEAD');assert not git('ls-files','--others','--exclude-standard')
dest.write_text(json.dumps(res,indent=2)+'\n')
