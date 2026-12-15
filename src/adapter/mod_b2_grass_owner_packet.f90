! Experimental original grass parameter binding to existing transactional owners.
module mod_b2_grass_owner_packet
 use iso_fortran_env,only:real64,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_wofost_rate_parameters
 use mod_wofost_rate_table
 use mod_wofost_crop_owner_state
 use mod_wofost_emergence_initialization
 use mod_wofost_one_day_structural_evolution,only:wofost_one_day_update_parameters_t
 use mod_fmr_wofost_crop_transaction
 use mod_crop_root_depth_rate_owner
 use mod_crop_adaptive_root_profile_owner
 use mod_wofost_grass_development
 implicit none
 private
 public::read_b2_grass_owner_packet
contains
 subroutine read_b2_grass_owner_packet(path,rates,dz_cm,parameters,state,status)
  character(*),intent(in)::path
  type(wofost_rate_parameter_bundle_t),intent(in)::rates
  real(real64),intent(in)::dz_cm(:)
  type(fmr_wofost_crop_transaction_parameters_t),intent(out)::parameters
  type(fmr_wofost_crop_transaction_state_t),intent(out)::state
  integer,intent(out)::status
  type(wofost_crop_owner_state_t)::owner
  type(wofost_one_day_update_parameters_t)::updates
  type(crop_root_depth_rate_parameters_t)::depth
  type(adaptive_root_profile_configuration_t)::profile
  type(grass_management_parameters_t)::management
  type(grass_management_continuation_t)::management_state
  type(wofost_rate_scalar_parameters_t)::scalars
  real(real64)::v(18)
  integer::u,io,i,n,code
  character(80)::magic
  character(20),parameter::names(18)=[character(20)::'TDWI','SPAN','SSA','SPA','RDI','RDC','RRI', &
   'RRIMIN','EXTENTCRIT','FGWRT','FDWRT','WRTMIN','SRL','AERATECRIT','MXGDMOW','DMRESTMOW','SWTSUM','SEQUENCE_LENGTH']
  parameters=fmr_wofost_crop_transaction_parameters_t();state=fmr_wofost_crop_transaction_state_t();status=1
  n=size(dz_cm)
  if(n<1.or.any(.not.ieee_is_finite(dz_cm)).or.any(dz_cm<=0))return
  if(.not.rates%ready())return
  scalars=rates%scalar_view();if(.not.scalars%grass_development)return
  open(newunit=u,file=path,status='old',action='read',iostat=io);if(io/=0)return
  read(u,'(a)',iostat=io)magic;if(io/=0)goto 900
  if(trim(magic)/='B2_GRASS_OWNERS_V1')goto 900
  do i=1,18
   read(u,*,iostat=io)magic,v(i);if(io/=0)goto 900
   if(trim(magic)/=trim(names(i)).or..not.ieee_is_finite(v(i)))goto 900
  enddo
  if(v(15)/=int(v(15)).or.v(17)/=int(v(17)).or.v(18)/=int(v(18)))goto 900
  ! Only mode1 uses the original fixed TSUM>=200 condition; mode2 requires
  ! additional original soil-temperature/warm-day parameters, never guessed.
  if(v(17)/=1)goto 900
  profile%adaptation%growth_adaptation_fraction=v(10);profile%adaptation%death_adaptation_fraction=v(11)
  profile%adaptation%minimum_root_biomass_per_cm=v(12);profile%adaptation%specific_root_length_m_per_kg=v(13)
  profile%maximum_root_depth_cm=v(6);profile%dz_cm=dz_cm
  allocate(profile%ztop_cm(n),profile%zbot_cm(n));profile%ztop_cm(1)=0
  do i=1,n
   if(i>1)profile%ztop_cm(i)=profile%zbot_cm(i-1)
   profile%zbot_cm(i)=profile%ztop_cm(i)-dz_cm(i)
  enddo
  call table('RDCTB',profile%initial_density);if(io/=0)goto 900
  call table('DMMOWTB',management%mowing_threshold);if(io/=0)goto 900
  call table('DELAYMOWTB',management%regrowth_delay);if(io/=0)goto 900
  read(u,'(a)',iostat=io)magic;if(io/=iostat_end)goto 900
  management%development%temperature_start_mode=int(v(17))
  management%max_growing_days=int(v(15));management%mowing_residual=v(16);management%sequence_length=int(v(18))
  depth%initial_root_depth_cm=v(5);depth%maximum_root_depth_cm=v(6);depth%maximum_daily_extension_cm=v(7)
  depth%minimum_daily_extension_cm=v(8);depth%extent_critical_fraction=v(9)
  depth%actual_extension_mode=CROP_ROOT_RATE_DROUGHT_SUPPLY
  depth%anaerobic_extension_gate_enabled=.true.;depth%aeration_critical_factor=v(14)
  ! Original MOD_params source constants (NIHIL,TINY,SMALL), not fitted data.
  depth%negligible_transpiration=1d-10;depth%negligible_root_growth=1d-3;depth%negligible_extension=1d-6
  updates%leaf_lifespan=v(2);updates%grass_development=.true.
  call construct_fmr_wofost_crop_transaction_parameters(rates,updates,v(3),v(4),parameters,code, &
   enable_potential_shadow=.true.,enable_anaerobic_root_growth_gate=.true.,aeration_critical_factor=v(14), &
   root_depth_parameters=depth,root_profile_configuration=profile,grass_management_parameters=management)
  if(code/=FMR_WOF38_OK)goto 900
  call initialize_wofost_emergence_owner(v(1),rates,owner,code)
  if(code/=WOFOST_EMERGENCE_INIT_OK)goto 900
  call initialize_fmr_wofost_crop_transaction_state(owner,state,code,enable_potential_shadow=.true., &
   root_depth_parameters=depth,root_profile_configuration=profile,grass_management=management_state)
  if(code/=FMR_WOF38_OK)goto 900
  status=0
900 close(u)
 contains
  subroutine table(expected,value)
   character(*),intent(in)::expected
   type(wofost_rate_table_t),intent(out)::value
   character(80)::name
   integer::count,j,st
   real(real64),allocatable::x(:),y(:)
   read(u,*,iostat=io)name,count;if(io/=0)return
   if(trim(name)/=expected.or.count<1.or.count>10000)then;io=1;return;endif
   allocate(x(count),y(count))
   do j=1,count
    read(u,*,iostat=io)x(j),y(j);if(io/=0)return
   enddo
   call construct_wofost_rate_table(x,y,value,st);if(st/=WOFOST_RATE_TABLE_OK)io=1
  end subroutine
 end subroutine
end module
