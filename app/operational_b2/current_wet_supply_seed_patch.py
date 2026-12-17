"""Default-off numerical seed recovery; native current operators remain authority."""
from pathlib import Path

def owned(path):
 p=Path(path).absolute()
 if p.is_symlink() or p.stat().st_nlink!=1:raise ValueError('independent source required')
 for q in p.parents:
  if(q/'.git').exists() or q.is_symlink() or getattr(q,'is_junction',lambda:False)():raise ValueError('external copy required')
 return p

def once(s,a,b):
 if s.count(a)!=1:raise ValueError((a[:100],s.count(a)))
 return s.replace(a,b,1)

def patch_shared(path):
 p=owned(path);raw=p.read_bytes();nl='\r\n' if b'\r\n'in raw else '\n';allsource=raw.decode().replace('\r\n','\n')
 start=allsource.index('module mod_b2_shared_surface_energy\n');end=allsource.index('\nend module',start)+len('\nend module')
 s=allsource[start:end]
 if 'operational_wet_supply_seed_retry' in s:raise ValueError('already patched')
 a=' type,public::b2_surface_request_t\n'
 s=once(s,a,a+'  logical::operational_wet_supply_seed_retry=.false.,operational_wet_supply_seed_child=.false.\n')
 a='   if(base%status/=B2_ENERGY_OK)then\n    y=base;call failed(1);return\n   endif'
 b="""   if(base%status/=B2_ENERGY_OK)then
    if(r%operational_wet_supply_seed_retry.and..not.r%operational_wet_supply_seed_child)then
     call retry_current_wet_supply_seed(r,x,base,base_probe%numerical_available,it,topology, &
      dry_branch,air_branch,use_reference,use_frozen,point_only,retry,diagnostics_unit)
     if(retry%produced)then
      y=retry;return ! Complete ordinary FULL child with its OWN coordinate metadata.
     endif
    endif
    y=base;call failed(1);return
   endif"""
 s=once(s,a,b)
 a='   if(topology/=0)return\n'
 s=once(s,a,'   if(r%operational_wet_supply_seed_child)return ! No hidden frozen/reduced/restart child search.\n'+a)
 s=once(s,'\nend module',HELPER+'\nend module')
 p.write_bytes((allsource[:start]+s+allsource[end:]).replace('\n',nl).encode())

def patch_boundary(path):
 p=owned(path);s=p.read_text();a='  current=r\n'
 s=once(s,a,a+'  current%operational_wet_supply_seed_retry=actual_context.and.operational_actual_ports_ready\n')
 p.write_text(s,newline='\n')

def patch_ground(path):
 p=owned(path);s=p.read_text();a='  scalar_request%operational_constitutive_probes=.false.\n'
 s=once(s,a,a+'  scalar_request%operational_wet_supply_seed_retry=.false.;scalar_request%operational_wet_supply_seed_child=.false.\n')
 p.write_text(s,newline='\n')

HELPER="""
 subroutine retry_current_wet_supply_seed(r,coordinate,original,numerical_base,it,topology, &
  dry_branch,air_branch,use_reference,use_frozen,point_only,y,unit)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(in)::original
  logical,intent(in)::numerical_base,use_reference,use_frozen,point_only
  integer,intent(in)::it,topology,dry_branch,air_branch
  type(b2_surface_result_t),intent(out)::y
  integer,optional,intent(in)::unit
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::point,child
  real(real64)::seed(5),step
  integer::k,j,ulps(3)
  y=b2_surface_result_t()
  if(.not.r%operational_wet_supply_seed_retry.or.r%operational_wet_supply_seed_child)return
  if(it/=1.or.numerical_base.or.use_reference.or.use_frozen.or.point_only.or.topology/=0)return
  if(dry_branch/=1.or.air_branch/=2)return
  if(.not.r%operational_actual_ground_ports.or..not.r%operational_combined_pond)return
  if(.not.allocated(r%operational_observed_vapor_mm))return
  if(size(r%operational_observed_vapor_mm)/=2)return
  if(.not.all(ieee_is_finite(r%operational_observed_vapor_mm)).or.any(r%operational_observed_vapor_mm<0))return
  if(.not.allocated(r%operational_wet_context).or..not.allocated(r%operational_ground_context))return
  if(operational_wet_mode(r%operational_wet_context)/=1.or.operational_ground_mode(r%operational_ground_context)/=1)return
  if(.not.all(ieee_is_finite(coordinate)).or.any(coordinate(1:4)<=0))return
  ! A numerical/private frame or default empty record cannot qualify.
  if(.not.original%operational_wet%available.or..not.original%operational_wet%canopy%produced)return
  if(.not.original%operational_wet%canopy%phase%produced.or. &
   .not.original%operational_wet%canopy%phase%ledger%admissible)return
  if(original%operational_wet%canopy%allocation%mean_wet_fraction/=1)return
  if(original%operational_ground%available.or.original%operational_ground%phase%produced)return
  if(.not.original%operational_ground%actual_vapor_bound.or.original%operational_ground%observed_vapor_mismatch)return
  request=r
  request%operational_wet_supply_seed_retry=.false.;request%operational_wet_supply_seed_child=.true.
  request%operational_constitutive_probes=.false.;request%operational_material_coordinate_hint=.true.
  request%operational_chord_newton=.false.;request%operational_previous_jacobian=.false.
  request%operational_jacobian_available=.false.;request%operational_absent_canopy_jacobian=.false.
  request%operational_one_sided_fd=.false.;request%operational_warm_double_sign_retry=.false.
  request%operational_current_wet_mixed_retry=.false.;request%operational_current_mixed_retry=.false.
  request%operational_initial_actual_port_probe=.false.
  request%operational_ground_mixed_liquid_retry=.false.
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
   if(.not.point%produced.or.point%status/=B2_ENERGY_OK)cycle
   if(.not.all(ieee_is_finite(point%residual)).or.maxval(abs(point%residual))>=1d-5)cycle
   if(.not.point%operational_wet%available.or..not.point%operational_ground%available)cycle
   if(.not.point%operational_wet%canopy%phase%produced.or..not.point%operational_ground%phase%produced)cycle
   if(.not.point%operational_wet%canopy%phase%ledger%admissible.or..not.point%operational_ground%phase%ledger%admissible)cycle
   call trial_b2_shared_surface(request,child,initial_guess=seed, &
    diagnostic_canopy_topology=topology,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
    reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
    opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.)
   if(child%produced)y=child
   if(present(unit))write(unit,*)'OPERATIONAL_CURRENT_WET_SUPPLY_SEED',k,seed(1)-coordinate(1),child%produced
   return ! At most ONE ordinary child; failed child leaves original refusal to caller.
  enddo
 end subroutine
"""
