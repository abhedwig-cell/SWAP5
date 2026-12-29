"""Coherent source/hash, physical-report and closed-owner refusal controls."""
import copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science83.current_scope import CONTRACT,DISPATCH,check,tree,blob_entry,validate
from tests.nomacro_science83.evidence import PINS,bounded_report,controls_report

def main():
 baseline=check();now=tree('HEAD');c=json.loads(git('show','HEAD:'+CONTRACT));paths=sorted(set(c['fixed_source_sha256'])|DISPATCH|{CONTRACT,'integration/nomacro-science83/STATUS.json'});current=blobs('HEAD',paths);controls=[]
 def refuse(label,entries,changes):
  try:validate(entries,lambda p:changes[p] if p in changes else current[p])
  except AssertionError:controls.append(label)
  else:raise AssertionError(('accepted unqualified coherent mutation',label))
 targets=['src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_surface_port_energy71.f90','src/process/mod_surface_gas_energy63.f90','app/hybrid_water/heat_accounting.f90','tests/nomacro_science82/verify.py','tests/nomacro_science83/phase_exhaustion_persistent83.f90','tests/nomacro_science82/native_cache82.py','tests/nomacro_science83/read_persistent83.py','tests/nomacro_science83/SELECT_NATIVE83.json']
 for path in targets:
  old=blobs('HEAD',[path])[path];body=old+b'\n! coherent unqualified alteration\n';entries=dict(now);entries[path]=blob_entry(body);contract=copy.deepcopy(c)
  if path in contract['fixed_source_sha256']:contract['fixed_source_sha256'][path]=H(body)
  cb=(json.dumps(contract,indent=2)+'\n').encode();entries[CONTRACT]=blob_entry(cb);refuse('source_and_matching_hash:'+path,entries,{path:body,CONTRACT:cb})
 statuspath='integration/nomacro-science83/STATUS.json';status=json.loads(current[statuspath])
 for key,value in [('whole_SWAP_energy_qualified',True),('universal_private_rollback_qualified',True),('production_B1_heat_defect_established',True),('historical_scientific_equivalence','QUALIFIED'),('excluded_pair_actual_selections',1),('native_original_HTTP_members',0),('native_exact_image_pair_comparisons',35)]:
  s=copy.deepcopy(status);s[key]=value;body=json.dumps(s).encode();entries=dict(now);entries[statuspath]=blob_entry(body);refuse('status:'+key,entries,{statuspath:body})
 local=RetainedArchive(PINS['local']);valid=json.loads(local.read('audit/PERSISTENT_O0_READ83_V1.json'));bounded_report(valid,False)
 for key,value in [('local_complete_energy',1.),('fixed_origin_global_complete_energy',1.),('shared_melt_mass_error',1e-10),('unchanged_primitive_interface_max',1e-6)]:
  r=copy.deepcopy(valid);r['maxima'][key]=value
  try:bounded_report(r,False)
  except AssertionError:controls.append('physical_report:'+key)
  else:raise AssertionError(('accepted corrupt physical report',key))
 for index,key,value in [(0,'actual_warm_melt_donor_C',0.),(0,'accepted_surface_temperature_available',True),(1,'phase_equations_selected',True),(1,'actual_warm_melt_donor_C',0.)]:
  r=copy.deepcopy(valid);r['rows'][index][key]=value
  try:bounded_report(r,False)
  except AssertionError:controls.append('warm_or_inactive_phase_report:'+str(index)+':'+key)
  else:raise AssertionError(('accepted corrupt phase selection or donor',index,key))
 control=json.loads(local.read('audit/PERSISTENT_O0_CONTROLS83_V1.json'));controls_report(control)
 control['inactive_phase_unknown_records_not_used_as_physical_zero']=False
 try:controls_report(control)
 except AssertionError:controls.append('inactive_phase_unknown_positive_control_changed')
 else:raise AssertionError('accepted false inactive-phase evidence')
 assert len(controls)==28
 assert git('rev-parse','HEAD').decode().strip()==baseline['actual_head'] and not git('status','--porcelain')
 print(json.dumps(dict(status='CURRENT83_28_COHERENT_SOURCE_STATUS_AND_PHYSICAL_REPORT_MUTATIONS_REFUSED',actual_head=baseline['actual_head'],controls=controls,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)))
if __name__=='__main__':main()
