"""Unconnected exact-request diagnostic shadow. No physical result is selected."""
from pathlib import Path

def patch_shared(path,exact_deficit=False):
 p=Path(path).absolute()
 if p.is_symlink() or p.stat().st_nlink!=1:raise ValueError('independent source required')
 for q in p.parents:
  if (q/'.git').exists() or q.is_symlink() or getattr(q,'is_junction',lambda:False)():raise ValueError('external copy required')
 raw=p.read_bytes();nl='\r\n' if b'\r\n' in raw else '\n';s=raw.decode().replace('\r\n','\n')
 if 'cat_current_wet_seed_shadow' in s:raise ValueError('already patched')
 start=s.index('module mod_b2_shared_surface_energy\n');end=s.index('\nend module',start)+len('\nend module')
 prefix=s[:start];suffix=s[end:];s=s[start:end]
 def once(a,b):
  nonlocal s
  if s.count(a)!=1:raise ValueError((a[:100],s.count(a)))
  s=s.replace(a,b,1)
 once('\ncontains\n','\n logical,save::cat_shadow_done=.false.,cat_shadow_active=.false. ! IO-only one-shot, never physical history.\ncontains\n')
 # The shadow reenters these native bodies. No operator expressions change.
 for name in ['evaluate','evaluate_solver','evaluate_native_impl','profile_native_evaluate_impl']:
  once(' subroutine '+name+'(',' recursive subroutine '+name+'(')
 a='   if(.not.y%operational_ground%available)then\n'
 hook='    if(.not.cat_shadow_done)call cat_current_wet_seed_shadow(r,coordinate,y,dry_branch,air_branch,topology)\n'
 once(a,a+hook)
 once('   if(topology/=0)return\n','   if(cat_shadow_active)return ! Shadow child cannot enter frozen/reduced/alternate restarts.\n   if(topology/=0)return\n')
 helper="""
 subroutine cat_current_wet_seed_shadow(r,coordinate,original,dry_branch,air_branch,topology)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(in)::original
  integer,intent(in)::dry_branch,air_branch,topology
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::point,child
  real(real64)::seed(5),step
  integer::k,j,ulps(3)
  if(cat_shadow_done)return
  if(r%seconds/=863.99999577552080d0.or.r%storage_mm/=.64516129032341007d0)return
  if(.not.r%operational_actual_ground_ports.or..not.original%operational_ground%actual_vapor_bound)return
  if(original%operational_ground%available.or.original%operational_ground%observed_vapor_mismatch)return
  if(dry_branch/=1.or.air_branch/=2.or.topology/=0)return
  if(.not.allocated(r%operational_wet_context).or..not.allocated(r%operational_ground_context))return
  if(operational_wet_mode(r%operational_wet_context)/=1)return
  if(operational_ground_mode(r%operational_ground_context)/=1)return
  if(.not.allocated(r%operational_observed_vapor_mm))return
  if(size(r%operational_observed_vapor_mm)/=2)return
  if(.not.all(ieee_is_finite(coordinate)).or.any(coordinate(1:4)<=0))return
  cat_shadow_done=.true. ! BEFORE any reentry; all shadow outputs are discarded.
  cat_shadow_active=.true.
  request=r
  request%operational_constitutive_probes=.false.
  request%operational_material_coordinate_hint=.true.
  request%operational_chord_newton=.false.;request%operational_previous_jacobian=.false.
  request%operational_jacobian_available=.false.;request%operational_absent_canopy_jacobian=.false.
  request%operational_one_sided_fd=.false.;request%operational_warm_double_sign_retry=.false.
  request%operational_current_wet_mixed_retry=.false.;request%operational_current_mixed_retry=.false.
  request%operational_initial_actual_port_probe=.false.
  write(6,*)'CAT_SHADOW_BEGIN_EXACT_CURRENT',coordinate,dry_branch,air_branch, &
   operational_wet_mode(request%operational_wet_context),operational_ground_mode(request%operational_ground_context)
  write(6,*)'CAT_SHADOW_FIXED_OBSERVED',request%operational_observed_vapor_mm
  ulps=[1,16,256]
  do k=1,7
   seed=coordinate
   if(k<=3)then
    do j=1,ulps(k)
     seed(1)=nearest(seed(1),-1d0)
    enddo
   else
    step=10d0**(-10+2*(k-4));seed(1)=coordinate(1)-step
   endif
   if(.not.ieee_is_finite(seed(1)).or.seed(1)<=0)cycle
   call trial_b2_shared_surface(request,point,initial_guess=seed, &
    diagnostic_canopy_topology=topology,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
    reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
    opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
   write(6,*)'CAT_SHADOW_POINT',k,seed(1)-coordinate(1),point%produced,point%status,point%solver_reason,point%residual
   write(6,*)'CAT_SHADOW_FULL_PHASES',point%operational_wet%available,point%operational_ground%available, &
    point%operational_wet%canopy%phase%produced,point%operational_ground%phase%produced, &
    point%operational_wet%canopy%phase%ledger%admissible,point%operational_ground%phase%ledger%admissible
   write(6,*)'CAT_SHADOW_TF_PORTS',point%operational_wet%canopy%liquid_throughfall, &
    point%operational_ground%requested_soil_vapor_mm,point%operational_ground%requested_surface_liquid_vapor_mm, &
    point%operational_ground%actual_vapor_bound,point%operational_ground%observed_vapor_mismatch
   if(.not.point%produced.or.point%status/=B2_ENERGY_OK)cycle
   if(.not.all(ieee_is_finite(point%residual)).or.maxval(abs(point%residual))>=1d-5)cycle
   if(.not.point%operational_wet%available.or..not.point%operational_ground%available)cycle
   if(.not.point%operational_wet%canopy%phase%produced.or..not.point%operational_ground%phase%produced)cycle
   if(.not.point%operational_wet%canopy%phase%ledger%admissible.or..not.point%operational_ground%phase%ledger%admissible)cycle
   call trial_b2_shared_surface(request,child,initial_guess=seed, &
    diagnostic_canopy_topology=topology,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
    reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
    opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
   write(6,*)'CAT_SHADOW_ONE_ORDINARY_CHILD_DISCARDED',child%produced,child%status,child%solver_reason,child%residual
   write(6,*)'CAT_SHADOW_CHILD_TARGETS',child%temperature
   exit ! At most ONE ordinary child, success or failure; never publish it.
  enddo
  cat_shadow_active=.false.
  write(6,*)'CAT_SHADOW_END_ORIGINAL_FAILURE_UNCHANGED'
 end subroutine
"""
 if exact_deficit:
  a='  if(size(r%operational_observed_vapor_mm)/=2)return\n'
  if helper.count(a)!=1:raise ValueError('exact observed pair anchor')
  helper=helper.replace(a,a+'''  if(original%operational_ground%phase%produced)return
  if(any(transfer(r%operational_observed_vapor_mm,[0_int64],2)/= &
   transfer([1.8711759550293534d-8,3.6723042451392018d-7],[0_int64],2)))return
''',1)
 once('\nend module',helper+'\nend module')
 p.write_bytes((prefix+s+suffix).replace('\n',nl).encode())
