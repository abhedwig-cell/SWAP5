"""One fixed endpoint per actual owner through the current native candidate/GROW closure."""
import sys,json
from pathlib import Path
import run_science03_history_point_response as p
from run_science03 import REPO,sha
original_program=p.program
EARLY=False

def program():
    text=original_program();marker='  logical::birth_found'
    text=text.replace(marker,marker+'''
  type(macropore_geometry_result_t)::frozen_geometry
  type(macropore_standard_storage_view_t)::frozen_view
  type(material_candidate_report_t)::candidate_report
  type(macropore_continuation_state_t)::frozen_candidate
  type(macropore_growing_exchange_result_t)::frozen_exchange
  type(material_node_frame_index_t),allocatable::frozen_indices(:)
  real(real64),allocatable::frozen_heads(:,:)
  real(real64)::frozen_theta(n)
''')
    a=text.index('  horizon_end=1d0+2d0**(-15);unit_work=0');b=text.index('  call encode_macropore_material_words(after%macropore,native_words',a)
    body='''  horizon_end=1d0+2d0**(-15);unit_work=0
  call evaluate_macropore_geometry(p%macropore%geometry,after%macropore%dynamic_volume_cp,frozen_geometry)
  call require(frozen_geometry%valid,'actual frozen geometry')
  call require(all(frozen_geometry%volume_domain_cp==after%macropore%volume_domain_cp),'same actual capacities')
  frozen_theta=after%water_content;frozen_theta(1)=common_theta
  call build_macropore_active_continuation_candidate(after%macropore,after%water_content,frozen_theta,frozen_geometry, &
    after%macropore%water_domain_cp,z,dz,horizon_end,ref,frozen_candidate,frozen_view,frozen_heads,candidate_report, &
    20000,node_indices=frozen_indices,allow_inactive_saturated=.true.)
  unit_work=candidate_report%work_used
  write(*,*)'FROZEN_CANDIDATE ',candidate_report%valid,candidate_report%status,candidate_report%work_used, &
    candidate_report%maximum_reference_error,candidate_report%macro_stock_change_cm
  call require(candidate_report%valid.and.unit_work<20000,'bounded actual candidate builder')
  call require(all(frozen_candidate%water_domain_cp==after%macropore%water_domain_cp),'frozen macro stocks')
  call evaluate_growing_history_exchange(frozen_candidate,ref,1,1,common_head,frozen_heads(1,1),1d0,1d0,.33d0, &
    xn,wn,frozen_exchange,20000-unit_work,frame_indices=frozen_indices(1)%candidate,bounded_source_enclosures=.true.)
  unit_work=unit_work+frozen_exchange%work_used
  write(*,'(A,*(ES27.17,1X))')'FROZEN_INPUT ',horizon_end,common_head,common_theta,frozen_heads(1,1), &
    frozen_candidate%material_history%common_reference(1)
  write(*,'(A,3L3,3I10,1X,A)')'FROZEN_STATUS ',frozen_exchange%valid,frozen_exchange%zero_new_material, &
    frozen_exchange%past_support_max_integrated,frozen_exchange%status,frozen_exchange%work_used,unit_work, &
    trim(frozen_exchange%failure_stage)
  write(*,'(A,*(ES27.17,1X))')'FROZEN_RATES ',frozen_exchange%rate_cm_per_day,frozen_exchange%darcy_rate_cm_per_day, &
    frozen_exchange%initial_excess_cm_per_day,frozen_exchange%past_excess_cm_per_day, &
    frozen_exchange%young_excess_cm_per_day,frozen_exchange%rate_cache_error_cm_per_day
  call require(frozen_exchange%valid.and.unit_work<=20000,'bounded actual GROW evaluation')
  call require(frozen_exchange%zero_new_material,'actual zero new material branch')
'''
    if EARLY:body=body.replace('horizon_end=1d0+2d0**(-15)','horizon_end=time+2d0**(-40)',1)
    return text[:a]+body+text[b:]

if __name__=='__main__':
    p.program=program;opt=sys.argv[1];EARLY=len(sys.argv)>2 and sys.argv[2]=='early'
    label='history-frozen-early' if EARLY else 'history-frozen-exchange'
    r=p.run(opt,label,'Actual native candidate builder and current198 GROW at one fixed future endpoint, common declared matrix probe, frozen stocks/geometry. No coupled advancement or publication.')
    r['current198_growing_source_sha256']=sha(REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90')
    r['candidate_builder_source_sha256']=sha(REPO/'src/runtime/mod_macropore_material_candidate.f90')
    for path in (p.ROOT/label/(opt+'-result.json'),Path(r['folder'])/'result.json'):path.write_text(json.dumps(r,indent=2)+'\n')
