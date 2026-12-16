program empty_ground_template_contract
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_ground_callback
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_restricted_surface_evaporation
 implicit none
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::base
 type(b2_phase_pool_forcing_t)::incoming
 type(operational_ground_context_t)::context
 type(operational_ground_receipt_t)::out
 type(b2_phase_pool_result_t)::native
 type(b2_phase_canopy_result_t)::canopy
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 real(real64)::nodes(8),t0,t1
 integer::i,j,status,um,un
 p%phase%available=.true.;p%phase%owner='EXACT_EMPTY_NATIVE_WORD_CONTROL'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
 p%retention=.07d0;p%pond_capacity=0;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.3d0;p%ice_k=2.2d0;p%water_k=.6d0;bp%cofred=.54d0
 nodes=[-49d0,-1d0,-0d0,0d0,5d0,49d0,58d0,9.32196d0]
 open(newunit=um,file='mapped.dat',access='stream',form='unformatted',status='replace')
 open(newunit=un,file='native.dat',access='stream',form='unformatted',status='replace')
 do j=1,4
  incoming=b2_phase_pool_forcing_t();base=b2_phase_pool_state_t();canopy=b2_phase_canopy_result_t()
  if(j==2)incoming%material_liquid_in=nearest(0d0,1d0)
  if(j==3)base%water%liquid=nearest(0d0,1d0)
  if(j==4)then
   canopy%produced=.true.;canopy%liquid_throughfall=nearest(0d0,1d0)
   canopy%phase%candidate%water%temperature=15
  endif
  call prepare_operational_ground_context(p,base,incoming,0d0,900d0,.5d0,10d0,bp,bs,context,status)
  if(status/=0)error stop 'native context'
  call select_operational_ground_mode(context,1)
  do i=1,size(nodes)
   call trial_operational_ground_callback(context,20d0,canopy,.01d0,nodes(i),out)
   if(.not.out%available)error stop 'actual native callback'
   call trial_b2_surface_phase_pool(p,base,out%forcing,native)
   if(.not.native%produced)error stop 'native owner reference'
   call dump(um,out%phase);call dump(un,native)
   if(j==2.and.out%phase%caloric%source_in(1,1)<=0)error stop 'subnormal source hidden'
   if(j==3.and.out%phase%caloric%m0(1,1)<=0)error stop 'subnormal base hidden'
   if(j==4.and.out%phase%caloric%source_in(1,1)<=0)error stop 'changed forcing key reused empty template'
  enddo
 enddo
 close(um);close(un)
 incoming=b2_phase_pool_forcing_t();base=b2_phase_pool_state_t();canopy=b2_phase_canopy_result_t()
 call prepare_operational_ground_context(p,base,incoming,0d0,900d0,.5d0,10d0,bp,bs,context,status)
 call select_operational_ground_mode(context,1)
 call trial_operational_ground_callback(context,20d0,canopy,.01d0,58.1d0,out)
 if(out%available)error stop 'domain was bypassed'
 call trial_operational_ground_callback(context,20d0,canopy,.01d0,ieee_value(0d0,ieee_quiet_nan),out)
 if(out%available)error stop 'NaN was bypassed'
 call cpu_time(t0)
 do i=1,2000
  call trial_operational_ground_callback(context,20d0,canopy,.01d0,nodes(mod(i,8)+1),out)
  if(.not.out%available)error stop 'benchmark native output'
 enddo
 call cpu_time(t1)
 print *,'EXACT_EMPTY_NATIVE_OWNER_WORDS',32,'CALLBACK_2000_CPU_SECONDS',t1-t0
contains
 subroutine dump(u,o)
  integer,intent(in)::u
  type(b2_phase_pool_result_t),intent(in)::o
  write(u)o%status,o%native_status,o%produced,o%empty_endpoint,o%candidate
  write(u)o%runoff,o%infiltration,o%pond_liquid,o%swe,o%resistance_m2_k_w
  write(u)o%liquid_specific_j_kg,o%vapor_specific_j_kg,o%ice_vapor_export
  write(u)o%caloric%phase,o%caloric%cp,o%caloric%href,o%caloric%tref,o%caloric%tmin,o%caloric%tmax
  write(u)o%caloric%properties_available,o%caloric%conduction_role,o%caloric%solid_role
  write(u)o%caloric%phase_owner,o%caloric%conduction_owner
  write(u)o%caloric%t0,o%caloric%t1,o%caloric%solid,o%caloric%m0,o%caloric%m1
  write(u)o%caloric%face,o%caloric%source_in,o%caloric%source_out,o%caloric%source_t
  write(u)o%caloric%boundary_t,o%caloric%transfer,o%caloric%conduction,o%caloric%heat
  write(u)o%caloric%inventory_known,o%caloric%source_t_known,o%caloric%boundary_t_known
  write(u)o%caloric%solid_known,o%caloric%conduction_known,o%caloric%heat_known,o%caloric%transfer_known
  write(u)o%ledger%status,o%ledger%evaluated,o%ledger%admissible
  write(u)o%ledger%phase_equilibrium_qualified,o%ledger%whole_swap_energy_qualified
  write(u)o%ledger%mass_residual,o%ledger%phase_column,o%ledger%energy_residual
  write(u)o%ledger%u0,o%ledger%u1,o%ledger%phase_energy_face,o%ledger%net_energy
  write(u)o%ledger%water_column,o%ledger%dry_gas_column,o%ledger%energy_column
 end subroutine
end program
