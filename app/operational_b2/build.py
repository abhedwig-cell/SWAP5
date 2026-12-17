"""Frozen opt-in integration build; original archive/reference are never edited."""
import argparse,hashlib,io,json,os,re,shutil,subprocess,sys,zipfile
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--sym',type=Path,required=True);a=p.parse_args()
 repo=Path(__file__).resolve().parents[2];root=a.out.resolve();root.mkdir(parents=True,exist_ok=True)
 frozen=root/'operational_sources';frozen.mkdir(exist_ok=True)
 owned={'build.py','patch.py','mod_operational_b2_boundary.f90','native_dispatch.f90',
        'thermal_patch.py','thermal_response.inc','thermal_tridag.inc','THERMAL_INTERFACE.md'}
 owned.update(['capacity_patch.py','mfp_patch.py','phase_callback_patch.py','ground_callback_patch.py',
               'mod_operational_b2_wet_callback.f90','mod_operational_b2_ground_callback.f90'])
 owned.add('mod_operational_b2_canopy_closure.f90')
 owned.add('mod_operational_b2_timing.f90')
 owned.add('profile_callback_patch.py')
 owned.add('caloric_observer_patch.py')
 owned.add('dry_branch_retry_patch.py')
 owned.update(['air_branch_retry_patch.py','material_context_patch.py','probe_phase_patch.py',
               'operational_probe_patch.py','shared_probe_patch.py'])
 owned.update(['quasi_newton_patch.py','shared_transfer_cache_patch.py',
               'mod_operational_b2_transfer_cache.f90'])
 owned.add('previous_jacobian_patch.py')
 owned.update(['previous_jacobian_carry_patch.py','full_ledger_observer_patch.py'])
 owned.add('canopy_quadrature_patch.py')
 owned.add('transfer_root_continuation_patch.py')
 owned.add('transfer_geometry_memo_patch.py')
 owned.add('material_coordinate_hint_patch.py')
 owned.update(['phase_event_newton_patch.py','cold_air_branch_retry_patch.py',
               'cold_dry_air_retry_patch.py','ground_endpoint_chart_retry_patch.py','dry_graph_material_patch.py'])
 owned.update(['ground_pond_patch.py','mod_operational_b2_ground_pond.f90'])
 owned.add('warm_unponded_interface_patch.py')
 owned.update(['ground_mixed_current_seed_patch.py','wet_mixed_current_seed_patch.py'])
 owned.update(['actual_vapor_binding_patch.py','absent_canopy_jacobian_patch.py'])
 owned.add('initial_actual_port_probe_patch.py')
 owned.add('partitioned_actual_point_patch.py')
 owned.add('operational_one_sided_fd_patch.py')
 owned.add('wet_dry_saturated_retry_patch.py')
 owned.update(['hourtail_history_patch.py','mod_operational_b2_hourtail_history.f90'])
 owned.add('rwu_endpoint_refresh_patch.py')
 owned.update(['warm_double_sign_retry_patch.py','scalar_hint_budget_patch.py'])
 owned.update(['ground_mixed_liquid_seed_patch.py','pure_branch_energy_retry_patch.py','rwu_flow_precision_patch.py'])
 owned.update(['corrector_budget_patch.py','mod_operational_b2_corrector_budget.f90','current_wet_supply_seed_patch.py'])
 owned.update(['exact_point_coordinate_patch.py','mod_operational_b2_zero_end_comparison.f90'])
 owned.update(['mod_operational_b2_capacity_event.f90','mod_operational_b2_daily_output.f90','native_daily_dispatch.f90'])
 owned.add('mod_operational_b2_step_output.f90')
 owned.update(['mod_operational_b2_ground_closure.f90','mod_operational_b2_snow.f90'])
 for name in owned:
  f=Path(__file__).with_name(name);shutil.copyfile(f,frozen/name)
 providers={}
 for f in (repo/'src').rglob('*.f90'):
  for module in re.findall(r'^\s*module\s+(?!procedure\b)(\w+)',f.read_text(errors='replace'),re.I|re.M):providers[module.lower()]=f
 native_providers={}
 for name in ['SWAP.ZIP','TTUTIL.ZIP']:
  data=subprocess.check_output(['git','show','d56aaaaf513f9dc060477ff4697043370e2e30f0:reference/swap-4.3.1/source-archives/'+name],cwd=repo)
  with zipfile.ZipFile(io.BytesIO(data)) as archive:
   for member in archive.namelist():
    if not member.lower().endswith(('.f90','.for')):continue
    for module in re.findall(r'^\s*module\s+(?!procedure\b)(\w+)',archive.read(member).decode('latin1'),re.I|re.M):
     native_providers[module.lower()]=name+'/'+member
 providers={k:v for k,v in providers.items() if k not in native_providers}
 selected={};pending=['mod_b2_shared_surface_energy']
 for f in frozen.glob('*.f90'):
  pending.extend(x.lower() for x in re.findall(r'^\s*use\s+(\w+)',f.read_text(errors='replace'),re.I|re.M))
 while pending:
  name=pending.pop()
  if name in selected or name not in providers:continue
  f=providers[name];selected[name]=f
  pending.extend(x.lower() for x in re.findall(r'^\s*use\s+(\w+)',f.read_text(errors='replace'),re.I|re.M))
 b2=root/'b2_sources';b2.mkdir(exist_ok=True)
 for f in set(selected.values()):shutil.copyfile(f,b2/f.name)
 identity={'scope':'DEVELOPMENTAL_OPERATIONAL_B2_NO_FULL_CALORIC_QUALIFICATION','git_source':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),
  'native_module_priority':native_providers,
  'operational_sha256':{f.name:sha(f) for f in frozen.iterdir()},'b2_source_sha256':{f.name:sha(f) for f in b2.iterdir()}}
 (root/'OPERATIONAL_SOURCE.json').write_text(json.dumps(identity,indent=2))
 template=(a.sym/'workflows/swap-wofost/legacy/operational_windows_build.py').read_text()
 shutil.copyfile(a.sym/'workflows/swap-wofost/legacy/v02_output_portability.patch',root/'v02_output_portability.patch')
 template=template.replace("        out=root/'gnu';out.mkdir(exist_ok=True);src=out/'source';src.mkdir(exist_ok=True)",
  "        sys.path.insert(0,str(root/'operational_sources'))\n"
  "        from patch import patch_original,patch_shared\n"
  "        patch_original(root/'source/SWAP')\n"
  "        import rwu_endpoint_refresh_patch\n"
  "        rwu_endpoint_refresh_patch.patch_rwu(root/'source/SWAP/RWU_micro.f90')\n"
  "        import rwu_flow_precision_patch\n"
  "        rwu_flow_precision_patch.patch_rwu(root/'source/SWAP/RWU_micro.f90')\n"
  "        import hourtail_history_patch as hourtail\n"
  "        hourtail.patch_dispatch(root/'operational_sources/native_dispatch.f90',enabled=True)\n"
  "        hourtail.patch_timecontrol(root/'source/SWAP/timecontrol.f90')\n"
  "        import corrector_budget_patch as corrector_budget\n"
  "        corrector_budget.patch_dispatch(root/'operational_sources/native_dispatch.f90',enabled=True)\n"
  "        corrector_budget.patch_timecontrol(root/'source/SWAP/timecontrol.f90',enabled=True)\n"
  "        import ground_pond_patch as ground_pond\n"
  "        ground_pond.patch_native(root/'source/SWAP')\n"
  "        import canopy_quadrature_patch\n"
  "        canopy_quadrature_patch.patch_canopy_interval(root/'b2_sources/mod_b2_canopy_interval.f90')\n"
  "        import transfer_root_continuation_patch\n"
  "        transfer_root_continuation_patch.patch_transfer(root/'b2_sources/mod_b2_atmospheric_transfer.f90')\n"
  "        import transfer_geometry_memo_patch as geometry_memo\n"
  "        geometry_memo.patch_transfer(root/'b2_sources/mod_b2_atmospheric_transfer.f90')\n"
  "        import caloric_observer_patch as caloric\n"
  "        caloric.patch_energy(root/'b2_sources/mod_phase_energy13.f90')\n"
  "        import full_ledger_observer_patch as full_observer\n"
  "        full_observer.patch_energy(root/'b2_sources/mod_phase_energy13.f90')\n"
  "        full_observer.patch_comparator(root/'b2_sources/mod_b2_canopy_demand_comparison.f90')\n"
  "        caloric.patch_pool(root/'b2_sources/mod_b2_surface_phase_pool.f90')\n"
  "        caloric.patch_bounds(root/'b2_sources/mod_b2_phase_trial_bounds.f90')\n"
  "        caloric.patch_condensate(root/'b2_sources/mod_b2_air_condensate_export.f90')\n"
  "        import material_context_patch as material\n"
  "        material.patch_pool(root/'b2_sources/mod_b2_surface_phase_pool.f90')\n"
  "        material.patch_bounds(root/'b2_sources/mod_b2_phase_trial_bounds.f90')\n"
  "        material.patch_coordinate(root/'b2_sources/mod_b2_phase_coordinate.f90')\n"
  "        material.patch_canopy(root/'b2_sources/mod_b2_phase_canopy.f90')\n"
  "        material.patch_condensate(root/'b2_sources/mod_b2_air_condensate_export.f90')\n"
  "        material.patch_wet(root/'operational_sources/mod_operational_b2_wet_callback.f90')\n"
  "        material.patch_ground(root/'operational_sources/mod_operational_b2_ground_callback.f90')\n"
  "        import probe_phase_patch as phase_probe\n"
  "        phase_probe.patch_water(root/'b2_sources/mod_pure_water_phase31.f90')\n"
  "        phase_probe.patch_pool(root/'b2_sources/mod_b2_surface_phase_pool.f90')\n"
  "        phase_probe.patch_canopy(root/'b2_sources/mod_b2_phase_canopy.f90')\n"
  "        phase_probe.patch_condensate(root/'b2_sources/mod_b2_air_condensate_export.f90')\n"
  "        import warm_unponded_interface_patch as warm_interface\n"
  "        warm_interface.patch_pool(root/'b2_sources/mod_b2_surface_phase_pool.f90')\n"
  "        import pure_branch_energy_retry_patch\n"
  "        pure_branch_energy_retry_patch.patch_pool(root/'b2_sources/mod_b2_surface_phase_pool.f90')\n"
  "        import operational_probe_patch as operational_probe\n"
  "        operational_probe.patch_wet(root/'operational_sources/mod_operational_b2_wet_callback.f90')\n"
  "        operational_probe.patch_ground(root/'operational_sources/mod_operational_b2_ground_callback.f90')\n"
  "        patch_shared(root/'b2_sources/mod_b2_shared_surface_energy.f90')\n"
  "        import phase_callback_patch as wet_callback\n"
  "        import ground_callback_patch as ground_callback\n"
  "        shared=root/'b2_sources/mod_b2_shared_surface_energy.f90'\n"
  "        canopy=root/'operational_sources/mod_operational_b2_canopy_closure.f90'\n"
  "        ground=root/'operational_sources/mod_operational_b2_ground_closure.f90'\n"
  "        wet_callback.patch_shared(shared);wet_callback.patch_canopy(canopy)\n"
  "        ground_callback.patch_shared(shared);ground_callback.patch_canopy(canopy);ground_callback.patch_ground(ground)\n"
  "        import dry_branch_retry_patch;dry_branch_retry_patch.patch_shared(shared)\n"
  "        import air_branch_retry_patch;air_branch_retry_patch.patch_shared(shared)\n"
  "        import shared_probe_patch;shared_probe_patch.patch_shared(shared)\n"
  "        ground_pond.patch_shared(shared)\n"
  "        ground_pond.patch_callback(root/'operational_sources/mod_operational_b2_ground_callback.f90')\n"
  "        warm_interface.patch_callback(root/'operational_sources/mod_operational_b2_ground_callback.f90')\n"
  "        import actual_vapor_binding_patch as actual_vapor\n"
  "        actual_vapor.patch_callback(root/'operational_sources/mod_operational_b2_ground_callback.f90')\n"
  "        import initial_actual_port_probe_patch as initial_port\n"
  "        initial_port.patch_callback(root/'operational_sources/mod_operational_b2_ground_callback.f90')\n"
  "        ground_pond.patch_ground_wrapper(ground)\n"
  "        actual_vapor.patch_wrapper(ground)\n"
  "        initial_port.patch_ground(ground)\n"
  "        import partitioned_actual_point_patch as partitioned_point\n"
  "        partitioned_point.patch_ground(ground)\n"
  "        import quasi_newton_patch;quasi_newton_patch.patch_shared(shared)\n"
  "        import previous_jacobian_patch;previous_jacobian_patch.patch_shared(shared)\n"
  "        import previous_jacobian_carry_patch;previous_jacobian_carry_patch.patch_shared(shared)\n"
  "        import absent_canopy_jacobian_patch;absent_canopy_jacobian_patch.patch_shared(shared)\n"
  "        import material_coordinate_hint_patch as material_hint\n"
  "        material_hint.patch_shared(shared);material_hint.patch_ground(ground)\n"
  "        import shared_transfer_cache_patch;shared_transfer_cache_patch.patch_shared(shared)\n"
  "        import profile_callback_patch;profile_callback_patch.patch_shared(shared)\n"
  "        import phase_event_newton_patch;phase_event_newton_patch.patch_shared(shared)\n"
  "        import cold_air_branch_retry_patch;cold_air_branch_retry_patch.patch_shared(shared)\n"
  "        import cold_dry_air_retry_patch;cold_dry_air_retry_patch.patch_shared(shared)\n"
  "        import ground_endpoint_chart_retry_patch;ground_endpoint_chart_retry_patch.patch_shared(shared)\n"
  "        import dry_graph_material_patch;dry_graph_material_patch.patch_shared(shared)\n"
  "        warm_interface.patch_shared(shared)\n"
  "        actual_vapor.patch_shared(shared)\n"
  "        initial_port.patch_shared(shared)\n"
  "        partitioned_point.patch_shared(shared)\n"
  "        actual_vapor.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        initial_port.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        partitioned_point.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        import ground_mixed_current_seed_patch as ground_mixed\n"
  "        import wet_mixed_current_seed_patch as wet_mixed\n"
  "        ground_mixed.patch_shared(shared);wet_mixed.patch_shared(shared)\n"
  "        ground_mixed.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        wet_mixed.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        import operational_one_sided_fd_patch as full_one_sided_fd\n"
  "        full_one_sided_fd.patch_shared(shared)\n"
  "        full_one_sided_fd.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        import wet_dry_saturated_retry_patch;wet_dry_saturated_retry_patch.patch_shared(shared)\n"
  "        import warm_double_sign_retry_patch as warm_double\n"
  "        warm_double.patch_shared(shared)\n"
  "        warm_double.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        import scalar_hint_budget_patch as scalar_budget\n"
  "        scalar_budget.patch_shared(shared);scalar_budget.patch_ground(ground);scalar_budget.patch_canopy(canopy)\n"
  "        scalar_budget.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90',work_cap=20000)\n"
  "        import ground_mixed_liquid_seed_patch as ground_liquid\n"
  "        ground_liquid.patch_shared(shared)\n"
  "        ground_liquid.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        import exact_point_coordinate_patch;exact_point_coordinate_patch.patch_shared(shared)\n"
  "        import current_wet_supply_seed_patch as wet_supply_seed\n"
  "        wet_supply_seed.patch_shared(shared)\n"
  "        wet_supply_seed.patch_ground(ground)\n"
  "        wet_supply_seed.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        geometry_memo.patch_shared(shared)\n"
  "        geometry_memo.patch_boundary(root/'operational_sources/mod_operational_b2_boundary.f90')\n"
  "        out=root/'gnu';out.mkdir(exist_ok=True);src=out/'source';src.mkdir(exist_ok=True)")
 template=template.replace('import argparse, hashlib, io, json, os, re, subprocess, time, zipfile',
  'import argparse, hashlib, io, json, os, re, subprocess, time, zipfile, sys')
 template=template.replace("for folder in [root/'ttutil/TTUTIL',root/'source/SWAP']:",
  "for folder in [root/'ttutil/TTUTIL',root/'source/SWAP',root/'b2_sources',root/'operational_sources']:")
 link_anchor="        run([str(a.compiler),*diagnostic_flags,*objects,'-o',str(exe)])"
 assert template.count(link_anchor)==1,'Unknown original link recipe'
 template=template.replace(link_anchor,
  "        response=root/'link_objects.rsp'\n"
  "        response.write_text('\\n'.join(chr(34)+Path(o).as_posix()+chr(34) for o in objects)+'\\n')\n"
  "        receipt['link_response_sha256']=sha(response.read_bytes())\n"
  "        run([str(a.compiler),*diagnostic_flags,'@'+str(response),'-o',str(exe)])")
 driver=root/'frozen_build_driver.py';driver.write_text(template)
 identity['driver_sha256']=sha(driver);(root/'OPERATIONAL_SOURCE.json').write_text(json.dumps(identity,indent=2))
 cp=subprocess.run([sys.executable,'-B',str(driver),str(root),'--swap-repo',str(repo)])
 # The original archive commit remains explicit; it is not the complete B2
 # application source identity consumed by admission/compiled-source checks.
 receipt_path=root/'BUILD_OPERATIONAL.json'
 if receipt_path.exists():
  receipt=json.loads(receipt_path.read_text())
  receipt['original_native_source_ref']=receipt['source_ref']
  receipt['operational_source_ref']=identity['git_source']
  receipt['source_ref']=identity['git_source']
  receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
 raise SystemExit(cp.returncode)
if __name__=='__main__':main()
