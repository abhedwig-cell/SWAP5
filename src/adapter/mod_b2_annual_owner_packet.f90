module mod_b2_annual_owner_packet
 use iso_fortran_env,only:real64,int64,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_wofost_rate_parameters
 use mod_wofost_rate_table
 use mod_wofost_crop_owner_state
 use mod_wofost_one_day_structural_evolution,only:wofost_one_day_update_parameters_t
 use mod_fmr_wofost_crop_transaction
 use mod_crop_root_depth_rate_owner
 use mod_crop_adaptive_root_profile_owner
 use mod_crop_lifecycle_continuation
 use mod_crop_preparation_sowing_preflight
 use mod_crop_germination_preflight
 use mod_crop_lifecycle_daily_composition
 implicit none
 private
 type,public::b2_annual_lifecycle_configuration_t
  logical::valid=.false.
  real(real64)::emergence_dry_weight=0,optimal_sum=0,base_temperature=0,max_effective_temperature=0
  real(real64)::dry_head=0,wet_head=0,germination_depth_cm=0,water_response_a=0
 end type
 public::read_b2_annual_owner_packet,propose_b2_annual_lifecycle
contains
 subroutine read_b2_annual_owner_packet(path,rates,dz_cm,crop_identity,parameters,state,lifecycle,status,first_air_temperature,first_average_head)
  character(*),intent(in)::path
  type(wofost_rate_parameter_bundle_t),intent(in)::rates
  real(real64),intent(in)::dz_cm(:)
  integer(int64),intent(in)::crop_identity
  type(fmr_wofost_crop_transaction_parameters_t),intent(out)::parameters
  type(fmr_wofost_crop_transaction_state_t),intent(out)::state
  type(b2_annual_lifecycle_configuration_t),intent(out)::lifecycle
  integer,intent(out)::status
  real(real64),optional,intent(in)::first_air_temperature,first_average_head
  type(wofost_crop_owner_state_t)::owner
  type(wofost_one_day_update_parameters_t)::updates
  type(crop_root_depth_rate_parameters_t)::depth
  type(adaptive_root_profile_configuration_t)::profile
  type(crop_lifecycle_continuation_t)::continuation
  type(crop_germination_candidate_t)::first_germination
  type(wofost_rate_scalar_parameters_t)::scalars
  real(real64)::v(25)
  integer::u,io,i,n,count,code
  character(80)::name
  real(real64),allocatable::x(:),y(:)
  character(20),parameter::names(25)=[character(20)::'TDWI','SPAN','SSA','SPA','DVSEND','RDI','RDC','RRI', &
   'RRIMIN','EXTENTCRIT','FGWRT','FDWRT','WRTMIN','SRL','AERATECRIT','SWPREP','SWSOW','SWGERM', &
   'TSUMEMEOPT','TBASEM','TEFFMX','HDRYGERM','HWETGERM','ZGERM','AGERM']
  parameters=fmr_wofost_crop_transaction_parameters_t();state=fmr_wofost_crop_transaction_state_t()
  lifecycle=b2_annual_lifecycle_configuration_t();status=1;n=size(dz_cm)
  if(n<1.or.any(.not.ieee_is_finite(dz_cm)).or.any(dz_cm<=0))return
  if(.not.rates%ready())return
  scalars=rates%scalar_view();if(scalars%grass_development)return
  open(newunit=u,file=path,status='old',action='read',iostat=io);if(io/=0)return
  read(u,'(a)',iostat=io)name;if(io/=0)goto 900
  if(trim(name)/='B2_ANNUAL_OWNERS_V1')goto 900
  do i=1,25
   read(u,*,iostat=io)name,v(i);if(io/=0)goto 900
   if(trim(name)/=trim(names(i)).or..not.ieee_is_finite(v(i)))goto 900
  enddo
  if(v(16)/=0.or.v(17)/=0.or.v(18)/=2)goto 900
  if(v(19)<=0.or.v(21)<=v(20).or.v(22)>=v(23).or.v(23)>=0.or.v(24)>0.or.v(25)<=0)goto 900
  if(-v(24)>sum(dz_cm))goto 900
  read(u,*,iostat=io)name,count;if(io/=0)goto 900
  if(trim(name)/='RDCTB'.or.count<1.or.count>10000)goto 900
  allocate(x(count),y(count))
  do i=1,count
   read(u,*,iostat=io)x(i),y(i);if(io/=0)goto 900
  enddo
  read(u,'(a)',iostat=io)name;if(io/=iostat_end)goto 900
  call construct_wofost_rate_table(x,y,profile%initial_density,code);if(code/=WOFOST_RATE_TABLE_OK)goto 900
  profile%adaptation%growth_adaptation_fraction=v(11);profile%adaptation%death_adaptation_fraction=v(12)
  profile%adaptation%minimum_root_biomass_per_cm=v(13);profile%adaptation%specific_root_length_m_per_kg=v(14)
  profile%maximum_root_depth_cm=v(7);profile%dz_cm=dz_cm
  allocate(profile%ztop_cm(n),profile%zbot_cm(n));profile%ztop_cm(1)=0
  do i=1,n
   if(i>1)profile%ztop_cm(i)=profile%zbot_cm(i-1)
   profile%zbot_cm(i)=profile%ztop_cm(i)-dz_cm(i)
  enddo
  depth%initial_root_depth_cm=v(6);depth%maximum_root_depth_cm=v(7);depth%maximum_daily_extension_cm=v(8)
  depth%minimum_daily_extension_cm=v(9);depth%extent_critical_fraction=v(10)
  depth%actual_extension_mode=CROP_ROOT_RATE_DROUGHT_SUPPLY
  depth%anaerobic_extension_gate_enabled=.true.;depth%aeration_critical_factor=v(15)
  depth%negligible_transpiration=1d-10;depth%negligible_root_growth=1d-3;depth%negligible_extension=1d-6
  updates%leaf_lifespan=v(2);updates%development_stage_end=v(5)
  call construct_fmr_wofost_crop_transaction_parameters(rates,updates,v(3),v(4),parameters,code, &
   enable_potential_shadow=.true.,enable_anaerobic_root_growth_gate=.true.,aeration_critical_factor=v(15), &
   root_depth_parameters=depth,root_profile_configuration=profile)
  if(code/=FMR_WOF38_OK)goto 900
  call initialize_b111_crop_lifecycle(crop_identity,0,0,2,continuation,code);if(code/=CROP_CONT_OK)goto 900
  if(present(first_air_temperature).neqv.present(first_average_head))goto 900
  if(present(first_air_temperature))then
   ! Operational source task2 immediately executes task3 on its first morning.
   call propose_crop_germination(2,0d0,v(19),v(20),v(21),first_air_temperature,first_average_head, &
    v(22),v(23),v(25),first_germination,code)
   if(code/=CROP_GERM_OK)goto 900
   continuation%germinated=first_germination%complete
   continuation%germination_temperature_sum=first_germination%next_temperature_sum
  endif
  ! Native inactive owner: source germination must precede actual emergence.
  call initialize_fmr_wofost_crop_transaction_state(owner,state,code,enable_potential_shadow=.true., &
   root_depth_parameters=depth,root_profile_configuration=profile,lifecycle_initial=continuation)
  if(code/=FMR_WOF38_OK)goto 900
  lifecycle%emergence_dry_weight=v(1);lifecycle%optimal_sum=v(19);lifecycle%base_temperature=v(20)
  lifecycle%max_effective_temperature=v(21);lifecycle%dry_head=v(22);lifecycle%wet_head=v(23)
  lifecycle%germination_depth_cm=v(24);lifecycle%water_response_a=v(25);lifecycle%valid=.true.
  status=0
900 close(u)
 end subroutine
 subroutine propose_b2_annual_lifecycle(crop,configuration,average_head,air_temperature, &
  plan,germination,revision,emergence,already_active,status)
  type(fmr_wofost_crop_transaction_state_t),intent(in)::crop
  type(b2_annual_lifecycle_configuration_t),intent(in)::configuration
  real(real64),intent(in)::average_head,air_temperature
  type(crop_daily_lifecycle_candidate_t),intent(out)::plan
  type(crop_germination_candidate_t),intent(out)::germination
  integer(int64),intent(out)::revision
  logical,intent(out)::emergence,already_active
  integer,intent(out)::status
  type(crop_lifecycle_continuation_t)::life
  type(wofost_crop_owner_state_t)::owner
  type(crop_preparation_sowing_candidate_t)::preparation
  logical::available
  integer::code
  plan=crop_daily_lifecycle_candidate_t();germination=crop_germination_candidate_t()
  emergence=.false.;already_active=.false.;revision=-1;status=1
  if(.not.crop%ready().or..not.configuration%valid)return
  call crop%snapshot_lifecycle(life,available);if(.not.available)return
  call crop%snapshot_owner(owner,available);if(.not.available)return
  revision=life%revision;already_active=owner%crop_is_emerged()
  if(already_active)then;status=0;return;endif
  ! Native previous-day accepted flags authorize emergence, never today's sum.
  if(life%prepared.and.life%sown.and.life%germinated)then
   emergence=.true.;status=0;return
  endif
  call propose_preparation_sowing(0,0,.false.,0d0,0d0,0d0,0d0,0d0,0d0, &
   life%preparation_delay,life%sowing_delay,1,1,preparation,code)
  if(code/=CROP_PREP_SOW_OK)return
  call propose_crop_germination(2,life%germination_temperature_sum,configuration%optimal_sum, &
   configuration%base_temperature,configuration%max_effective_temperature,air_temperature,average_head, &
   configuration%dry_head,configuration%wet_head,configuration%water_response_a,germination,code)
  if(code/=CROP_GERM_OK)return
  call compose_crop_lifecycle_daily_candidate(preparation,germination,plan,code, &
   previous_sown=life%sown,previous_germinated=life%germinated)
  if(code/=CROP_DAILY_OK)return
  status=0
 end subroutine
end module
