! Experimental adapter. Derives views from a committed native crop transaction;
! it neither reads historical daily biomass nor advances a crop on rejected steps.
module mod_b2_accepted_crop_root_binding
 use iso_fortran_env,only:real64
 use mod_fmr_wofost_crop_transaction,only:fmr_wofost_crop_transaction_state_t
 use mod_wofost_crop_owner_state,only:wofost_crop_owner_state_t,WOFOST_CROP_OWNER_OK
 use mod_crop_adaptive_root_profile_owner,only:adaptive_root_profile_state_t,ADAPTIVE_ROOT_PROFILE_OK
 use mod_crop_root_depth_rate_owner,only:crop_root_depth_rate_state_t
 use mod_crop_root_biomass_distribution,only:crop_root_biomass_distribution_t,derive_crop_root_biomass_distribution, &
  ROOT_BIOMASS_DISTRIBUTION_OK
 use mod_b2_vegetation_root_composition,only:b2_vegetation_root_configuration_t,B2_ROOT_OK,B2_ROOT_INVALID
 implicit none
 private
 public::bind_b2_accepted_adaptive_crop_roots,bind_b2_current_adaptive_crop_roots
contains
 subroutine bind_b2_current_adaptive_crop_roots(committed,template,dz_cm,specific_root_length,configuration,status)
  type(fmr_wofost_crop_transaction_state_t),intent(in)::committed
  type(b2_vegetation_root_configuration_t),intent(in)::template
  real(real64),intent(in)::dz_cm(:),specific_root_length
  type(b2_vegetation_root_configuration_t),intent(out)::configuration
  integer,intent(out)::status
  type(crop_root_depth_rate_state_t)::depth
  type(wofost_crop_owner_state_t)::owner
  integer::i,k
  real(real64)::bottom
  logical::available
  configuration=b2_vegetation_root_configuration_t();status=B2_ROOT_INVALID
  if(.not.committed%ready())return
  call committed%snapshot_owner(owner,available);if(.not.available)return
  k=0
  if(owner%crop_is_emerged())then
   call committed%snapshot_root_depth(depth,available);if(.not.available)return
   bottom=0
   do i=1,size(dz_cm)
    bottom=bottom-dz_cm(i)
    if(bottom+depth%actual_root_depth_cm<1d-8)then
     k=i;exit
    endif
   enddo
   if(k==0)return
  endif
  call bind_b2_accepted_adaptive_crop_roots(committed,template,dz_cm,k,specific_root_length,configuration,status)
 end subroutine
 subroutine bind_b2_accepted_adaptive_crop_roots(committed,template,dz_cm,rooted_nodes,specific_root_length,configuration,status)
  type(fmr_wofost_crop_transaction_state_t),intent(in)::committed
  type(b2_vegetation_root_configuration_t),intent(in)::template
  real(real64),intent(in)::dz_cm(:),specific_root_length
  integer,intent(in)::rooted_nodes
  type(b2_vegetation_root_configuration_t),intent(out)::configuration
  integer,intent(out)::status
  type(wofost_crop_owner_state_t)::owner
  type(adaptive_root_profile_state_t)::profile
  type(crop_root_biomass_distribution_t)::distribution
  real(real64),allocatable::cdf(:)
  real(real64)::root_biomass
  logical::available
  integer::code,n,k
  configuration=b2_vegetation_root_configuration_t();status=B2_ROOT_INVALID
  n=size(dz_cm);k=rooted_nodes
  if(n<=0.or.k<0.or.k>n.or.specific_root_length<=0)return
  if(.not.committed%ready())return
  call committed%snapshot_owner(owner,available)
  if(.not.available)return
  if(owner%validate()/=WOFOST_CROP_OWNER_OK)return
  configuration=template;configuration%rooted_nodes=k;configuration%dz_cm=dz_cm
  if(.not.owner%crop_is_emerged())then
   if(k/=0)return
   configuration%root_length_density_cm_cm3=spread(0d0,1,n)
   configuration%w_root_kg_m=[real(real64)::];configuration%w_root_z0_kg_m3=[real(real64)::]
   configuration%root_cumulative_fraction=[0d0]
   status=B2_ROOT_OK;return
  end if
  if(k==0)return
  call committed%snapshot_root_profile(profile,available)
  if(.not.available)return
  call profile%cumulative_root_fraction(k,cdf,code)
  if(code/=ADAPTIVE_ROOT_PROFILE_OK)return
  call owner%read_actual_root_biomass(root_biomass,available,code)
  if(code/=WOFOST_CROP_OWNER_OK.or..not.available)return
  call derive_crop_root_biomass_distribution(root_biomass,specific_root_length,dz_cm(:k),cdf,distribution,code)
  if(code/=ROOT_BIOMASS_DISTRIBUTION_OK)return
  configuration%root_cumulative_fraction=cdf
  configuration%root_length_density_cm_cm3=spread(0d0,1,n)
  configuration%root_length_density_cm_cm3(:k)=distribution%length_cm_cm3
  configuration%w_root_kg_m=spread(1d0/specific_root_length,1,k)
  configuration%w_root_z0_kg_m3=distribution%node_top_density_kg_m3
  status=B2_ROOT_OK
 end subroutine
end module
