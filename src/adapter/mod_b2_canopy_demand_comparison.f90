! Component comparison only: never certifies a coupled physical interval.
module mod_b2_canopy_demand_comparison
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_surface_phase_pool
 use mod_b2_phase_canopy
 use mod_phase_energy13
 implicit none
 private
 type,public::b2_canopy_demand_comparison_t
  logical::comparison_valid=.false.
  integer::status=1
  type(b2_phase_canopy_result_t)::previous,current
  ! Columns previous/current. Rows: signed wet vapor; dry condensation;
  ! retained L/I/snow-I; throughfall L/I/snow-I; native gross source-out L/V/I.
  real(real64)::water_mm(11,2)=0,water_difference_mm(11)=0
  ! Stock; source-out L/V/I; source-in L/V/I; heat; true exterior;
  ! left/right face enthalpies L/V/I (signed native face); net conduction;
  ! individual retained phase stock enthalpies L/V/I (no cancellation).
  real(real128)::energy_j_m2(19,2)=0,energy_difference_j_m2(19)=0
  real(real64)::mean_wet_fraction(2)=0
 end type
 public::compare_b2_phase_canopy_demands
contains
 subroutine compare_b2_phase_canopy_demands(p,base,capacity,rain,snow,rain_c,snow_c,node_c,previous_demand,current_demand, &
  heat_j_m2,out,dry_demand,dry_liquid,dry_ice,dry_c)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::base
  real(real64),intent(in)::capacity,rain,snow,rain_c,snow_c,node_c,previous_demand,current_demand,heat_j_m2
  real(real64),intent(in)::dry_demand,dry_liquid,dry_ice,dry_c
  type(b2_canopy_demand_comparison_t),intent(out)::out
  integer::j,k,l,st
  real(real128)::h
  real(real64)::donor
  type(b2_phase_canopy_result_t)::v
  out=b2_canopy_demand_comparison_t()
  if(any(.not.ieee_is_finite([capacity,rain,snow,rain_c,snow_c,node_c,previous_demand,current_demand,heat_j_m2, &
   dry_demand,dry_liquid,dry_ice,dry_c])))return
  ! SAME physical base, current dry material inputs and Q for both calls.
  ! No target-temperature heat recalibration, no state mutation, no floors.
  do j=1,2
   if(j==1)then
    call trial_b2_phase_canopy(p,base,capacity,rain,snow,rain_c,snow_c,node_c,previous_demand,heat_j_m2,v, &
     dry_demand,dry_liquid,dry_ice,dry_c)
    out%previous=v
   else
    call trial_b2_phase_canopy(p,base,capacity,rain,snow,rain_c,snow_c,node_c,current_demand,heat_j_m2,v, &
     dry_demand,dry_liquid,dry_ice,dry_c)
    out%current=v
   endif
   if(.not.v%produced)return
   out%water_mm(:,j)=[v%allocation%wet_vapor_mm,v%allocation%dry_condensation_mm, &
    v%phase%candidate%water%liquid,v%phase%candidate%water%ice,v%phase%candidate%snow_ice, &
    v%liquid_throughfall,v%ice_throughfall,v%snow_ice_throughfall,v%phase%caloric%source_out(:,1)]
   out%mean_wet_fraction(j)=v%allocation%mean_wet_fraction
   out%energy_j_m2(1,j)=sum(real(v%phase%ledger%u1,real128))
   do k=1,3
    call observe_specific_enthalpy_phase_energy13(v%phase%caloric,k,v%phase%caloric%t1(1),.true.,h,st)
    if(st/=PE_OK)return
    out%energy_j_m2(k+1,j)=real(v%phase%caloric%source_out(k,1),real128)*h
    out%energy_j_m2(k+16,j)=real(v%phase%caloric%m1(k,1),real128)*h
    call observe_specific_enthalpy_phase_energy13(v%phase%caloric,k,v%phase%caloric%source_t(k,1),.true.,h,st)
    if(st/=PE_OK)return
    out%energy_j_m2(k+4,j)=real(v%phase%caloric%source_in(k,1),real128)*h
    do l=1,2
     donor=v%phase%caloric%t1(1)
     if((l==1.and.v%phase%caloric%face(k,l)>0).or.(l==2.and.v%phase%caloric%face(k,l)<0)) &
      donor=v%phase%caloric%boundary_t(k,l)
     call observe_specific_enthalpy_phase_energy13(v%phase%caloric,k,donor,.true.,h,st)
     if(st/=PE_OK)return
     out%energy_j_m2(9+(l-1)*3+k,j)=real(v%phase%caloric%face(k,l),real128)*h
    enddo
   enddo
   out%energy_j_m2(8,j)=sum(real(v%phase%caloric%heat,real128))
   out%energy_j_m2(16,j)=real(v%phase%caloric%conduction(1),real128)-real(v%phase%caloric%conduction(2),real128)
   call observe_exterior_phase_energy13(v%phase%caloric,out%energy_j_m2(9,j),st)
   if(st/=PE_OK)return
  enddo
  out%water_difference_mm=out%water_mm(:,2)-out%water_mm(:,1)
  out%energy_difference_j_m2=out%energy_j_m2(:,2)-out%energy_j_m2(:,1)
  if(any(.not.ieee_is_finite(out%water_difference_mm)).or.any(.not.ieee_is_finite(out%energy_difference_j_m2)))return
  out%comparison_valid=.true.;out%status=0
 end subroutine
end module
