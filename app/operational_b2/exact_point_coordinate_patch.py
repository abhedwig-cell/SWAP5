"""Preserve CURRENT produced solver coordinates for a SAME-call FULL certificate.

Numeric point metadata only; never used by FromPrevious, never operator/state cache.
Apply after warm/mixed Shared patches, before descriptor memo. Canonical src untouched.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('exact point anchor',a[:100],s.count(a)))
 return s.replace(a,b,1)
def patch_shared(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source must not be patched')
 s=p.read_text()
 marker='  real(real64)::solver_last_step(5)=0,solver_last_candidate(5)=0\n'
 fields="""  ! CURRENT-call numerical coordinate receipt; no physical authority.
  logical::operational_raw_point_available=.false.
  real(real64)::operational_raw_point(5)=0
  integer::operational_raw_point_dry_branch=0,operational_raw_point_air_branch=0,operational_raw_point_topology=0
"""
 s=once(s,marker,marker+fields)
 marker='    y=base;y%iterations=it;y%produced=.true.;y%solver_one_sided_columns=one_sided\n'
 publication="""    ! AFTER mandatory FULL, residual, sign and phase admission.
    if(r%operational_combined_pond.and.allocated(r%operational_ground_context).and.topology==0)then
     y%operational_raw_point_available=all(ieee_is_finite(x))
     y%operational_raw_point=x
     y%operational_raw_point_dry_branch=dry_branch;y%operational_raw_point_air_branch=air_branch
     y%operational_raw_point_topology=topology
    endif
"""
 s=once(s,marker,marker+publication)
 start=s.index(' subroutine certify_operational_shared_phase_point(');end=s.index('\n end subroutine',start)+len('\n end subroutine');part=s[start:end]
 marker='  call trial_b2_shared_surface(request,fresh,initial_guess=seed,dry_condensation_branch=dry_branch, &'
 replacement="""  ! Only the caller's CURRENT produced surface inside this existing closure
  ! may supply a raw point. CURRENT request/contexts are cloned above. This
  ! is never a continuation/from-previous hint or a cached physical result.
  if(current_raw_point_consistent(request,previous))then
   seed=previous%operational_raw_point
  endif
"""
 part=once(part,marker,replacement+marker);s=s[:start]+part+s[end:]
 # The profiler may prepend its own module; insert only in the Shared owner.
 owner=s.index('\nmodule mod_b2_shared_surface_energy\n')
 prefix=s[:owner];body=s[owner:]
 body=once(body,'\nend module\n','\n'+CONSISTENCY+'\nend module\n')
 p.write_text(prefix+body,newline='\n')

CONSISTENCY=""" logical function current_raw_point_consistent(r,previous)result(ok)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous
  real(real64)::t,chi,hc
  integer::status,kind
  ok=.false.
  if(.not.r%operational_combined_pond.or..not.previous%produced)return
  if(previous%status/=B2_ENERGY_OK.or..not.previous%operational_raw_point_available)return
  if(previous%operational_raw_point_topology/=0)return
  if(previous%operational_raw_point_dry_branch/=previous%dry_condensation_branch)return
  if(previous%operational_raw_point_air_branch/=previous%air_condensation_branch)return
  if(any(.not.ieee_is_finite(previous%operational_raw_point)))return
  if(previous%operational_raw_point(5)/1000d0/=previous%node_q)return
  if(allocated(r%operational_wet_context))then
   if(.not.previous%operational_wet%available)return
   if(operational_wet_mode(r%operational_wet_context)/=previous%operational_wet%coordinate_mode)return
   call decode_operational_wet_coordinate(r%operational_wet_context,previous%operational_raw_point(1),t,chi,hc,status)
   if(status/=0)return
   if(t/=previous%operational_wet%target_c.or.chi/=previous%operational_wet%target_ice_fraction)return
  else
   if(previous%operational_raw_point(1)/=previous%temperature(1))return
  endif
  if(.not.allocated(r%operational_ground_context))return
  if(.not.previous%operational_ground%available)return
  if(operational_ground_mode(r%operational_ground_context)/=previous%operational_ground%coordinate_mode)return
  call decode_operational_ground_coordinate(r%operational_ground_context,previous%operational_raw_point(3),t,chi,hc,status)
  if(status/=0)return
  if(t/=previous%operational_ground%target_c.or.chi/=previous%operational_ground%target_ice_fraction)return
  if(r%dew_model==1.and.previous%dry_condensation_branch==2)then
   if(.not.allocated(r%air_phase_parameters))return
   call decode_b2_condensate_coordinate(r%air_phase_parameters,previous%operational_raw_point(2),t,chi,hc,status)
   if(status/=0)return
   kind=0;if(chi==1)kind=1
   if(chi>0.and.chi<1)kind=2
   if(t/=previous%temperature(2).or.kind/=previous%dry_phase_class)return
  else
   if(previous%operational_raw_point(2)/=previous%temperature(2))return
  endif
  if(previous%air_condensation_branch==2)then
   if(.not.allocated(r%air_phase_parameters))return
   call decode_b2_condensate_coordinate(r%air_phase_parameters,previous%operational_raw_point(4),t,chi,hc,status)
   if(status/=0)return
   kind=0;if(chi==1)kind=1
   if(chi>0.and.chi<1)kind=2
   if(t/=previous%temperature(4).or.kind/=previous%air_phase_class)return
  else
   if(previous%operational_raw_point(4)/=previous%temperature(4))return
  endif
  ! Consistency is only seed/caller-lineage protection. The public point
  ! helper still executes CURRENT FULL native operators and ALL predicates.
  ok=.true.
 end function
"""
