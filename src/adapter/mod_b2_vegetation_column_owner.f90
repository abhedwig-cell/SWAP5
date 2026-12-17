! Source-bound WOFOST composition for an actual native B2 column.
! Accepted soil/crop kernels alone publish state. No historical growth replay.
module mod_b2_vegetation_column_owner
 use iso_fortran_env,only:real64,int64,int8,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_kernel_transactions
 use mod_b2_kernel_state_adapter
 use mod_b2_native_crop_daily_bridge
 use mod_b2_wofost_parameter_packet
 use mod_b2_grass_owner_packet
 use mod_b2_annual_owner_packet
 use mod_b2_micro_root_packet
 use mod_b2_crop_day_preparation
 use mod_b2_accepted_crop_root_binding
 use mod_b2_vegetation_root_composition
 use mod_b2_shared_surface_energy
 use mod_b110_default_mvg_provider
 use mod_bartholomeus_parameter_contract,only:construct_bartholomeus_dataset
 use mod_fmr_wofost_crop_transaction
 use mod_wofost_crop_owner_state
 use mod_wofost_rate_parameters
 use mod_wofost_rate_table
 use mod_wofost_one_day_structural_evolution,only:wofost_one_day_forcing_t,wofost_one_day_rate_packet_t
 use mod_wofost_oxygen_respiration
 use mod_crop_lifecycle_daily_composition
 use mod_crop_germination_preflight
 use mod_crop_rotation_calendar
 use mod_swap_daily_weather_file_adapter,only:swap_weather_calendar_day
 use mod_b2_prescribed_vegetation_packet
 use mod_b2_interval_state,only:b2_crc64
 use mod_b2_vegetation_image_identity,only:B2_VEGETATION_IMAGE_ID
 implicit none
 private
 type,public::b2_vegetation_column_owner_t
  private
  character(2048)::directory=''
  type(wofost_rate_parameter_bundle_t)::rates
  type(b2_vegetation_root_configuration_t)::root_template
  type(b2_native_crop_daily_bridge_t)::bridge
  type(b2_annual_lifecycle_configuration_t)::annual
  type(wofost_rate_table_t)::height
  type(crop_calendar_t)::calendar
  type(b2_prescribed_vegetation_t)::prescribed
  type(wofost_one_day_forcing_t)::weather
  real(real64),allocatable::dz(:)
  real(real64)::ssa=0,spa=0,srl=0,kdir=0,kdif=0,rsc=0,cap_lai_mm=0,previous_drought=0
  real(real64)::day=0,phase_a_pgass=0,epoch_day=0
  real(real64)::day_stats(7)=0
  integer::kind=0,calendar_index=0,rooted_nodes=0
  type(fmr_wofost_crop_transaction_state_t)::completed_crop
  type(wofost_one_day_rate_packet_t)::completed_rates
  real(real64)::completed_stats(7)=0,completed_day=0
  logical::completed_available=.false.
  logical::initialized=.false.,pending=.false.,active_day=.false.
 contains
  procedure::initialize=>initialize_owner
  procedure::prepare_day=>prepare_owner_day
  procedure::bind_interval_root_history=>bind_owner_interval_root_history
  procedure::admit_interval=>admit_owner_interval
  procedure::finish_active_day=>finish_owner_active_day
  procedure::snapshot_crop=>snapshot_owner_crop
  procedure::snapshot_daily_rates=>snapshot_owner_daily_rates
  procedure::snapshot_daily_completion=>snapshot_owner_daily_completion
  procedure::write_restart=>write_owner_restart
  procedure::read_restart=>read_owner_restart
 end type
 public::b2_vegetation_calendar_day
contains
 function source_crc(self)result(crc)
  class(b2_vegetation_column_owner_t),intent(in)::self
  integer(int64)::crc
  integer(int8),allocatable::allbytes(:),bytes(:)
  character(32)::names(4)
  integer::i,count,u,io,n
  crc=0;allocate(allbytes(0));count=1
  if(self%kind==0)then
   names(1)='bare.in'
  else if(self%kind==2)then
   names(1)='prescribed_crops.in'
  else
   count=4;names=[character(32)::'wofost_rates.in','micro_roots.in','crop_canopy.in','grass_owners.in']
   if(self%kind==1)names(4)='annual_owners.in'
  endif
  do i=1,count
   open(newunit=u,file=trim(self%directory)//'/'//trim(names(i)),status='old',access='stream',form='unformatted',action='read',iostat=io)
   if(io/=0)return
   inquire(unit=u,size=n)
   if(n<1.or.n>16000000)then;close(u);return;endif
   allocate(bytes(n));read(u,iostat=io)bytes;close(u);if(io/=0)return
   allbytes=[allbytes,transfer(names(i),[0_int8]),transfer(n,[0_int8]),bytes];deallocate(bytes)
  enddo
  crc=b2_crc64(allbytes)
 end function
 subroutine write_owner_restart(self,path,identity,physical,status)
  class(b2_vegetation_column_owner_t),intent(in)::self
  character(*),intent(in)::path,identity
  type(kernel_committed_state_t),intent(in)::physical
  integer,intent(out)::status
  integer::u,io,nbytes,flags(3)
  integer(int64)::crc,configuration
  integer(int8),allocatable::bytes(:)
  real(real64)::physical_time,weather(13)
  logical::available
  status=1
  if(.not.self%initialized.or.verify(B2_VEGETATION_IMAGE_ID,'0')==0)return
  call physical%current_time(physical_time,available);if(.not.available)return
  configuration=source_crc(self);if(configuration==0)return
  flags=[merge(1,0,self%pending),merge(1,0,self%active_day),merge(1,0,self%calendar_index>0.and.(self%kind==1.or.self%kind==3))]
  weather=[self%weather%grass_soil_temperature_c,self%weather%minimum_temperature,self%weather%average_temperature, &
   self%weather%daytime_average_temperature,self%weather%global_radiation,self%weather%daylength_hours, &
   self%weather%photoperiodic_daylength_hours,self%weather%sinld,self%weather%cosld,self%weather%diffuse_perpendicular_radiation, &
   self%weather%daily_sine_solar_elevation_integral,self%weather%co2_efficiency_factor,self%weather%co2_amax_factor]
  open(newunit=u,file=path,status='new',access='stream',form='unformatted',action='readwrite',iostat=io);if(io/=0)return
  write(u,iostat=io)'B2-VEGETATION-C1 ',identity,B2_VEGETATION_IMAGE_ID,configuration, &
   physical%current_lineage_id(),physical%current_revision(),physical_time,self%kind,self%calendar_index, &
   flags,self%epoch_day,self%day,self%previous_drought,self%phase_a_pgass,self%day_stats, &
   self%weather%calendar_day_of_year,merge(1,0,self%weather%grass_soil_temperature_available),weather
  if(io/=0)goto 900
  if(flags(3)==1)then
   call self%bridge%write_stream(u,io);if(io/=0)goto 900
  endif
  inquire(unit=u,pos=nbytes);nbytes=nbytes-1;allocate(bytes(nbytes));flush(u)
  read(u,pos=1,iostat=io)bytes;if(io/=0)goto 900
  crc=b2_crc64(bytes);write(u,pos=nbytes+1,iostat=io)crc
  if(io==0)status=0
900 close(u)
 end subroutine
 subroutine read_owner_restart(self,path,identity,physical,status)
  class(b2_vegetation_column_owner_t),intent(inout)::self
  character(*),intent(in)::path,identity
  type(kernel_committed_state_t),intent(in)::physical
  integer,intent(out)::status
  type(b2_vegetation_column_owner_t)::candidate
  type(fmr_wofost_crop_transaction_parameters_t)::parameters
  type(fmr_wofost_crop_transaction_state_t)::initial
  integer::u,io,nbytes,flags(3),kind,calendar_index,doy,soil_known,position
  integer(int64)::crc,configuration,lineage,revision
  integer(int8),allocatable::bytes(:)
  real(real64)::time,expected_time,weather(13)
  character(17)::magic
  character(64)::stored_identity,image
  logical::available
  status=1;if(.not.self%initialized)return
  open(newunit=u,file=path,status='old',access='stream',form='unformatted',action='read',iostat=io);if(io/=0)return
  inquire(unit=u,size=nbytes)
  if(nbytes<200.or.nbytes>16000000)goto 900
  allocate(bytes(nbytes-8));read(u,iostat=io)bytes,crc;if(io/=0)goto 900
  if(crc/=b2_crc64(bytes))goto 900
  candidate=self;status=2
  read(u,pos=1,iostat=io)magic,stored_identity,image,configuration,lineage,revision,time,kind,calendar_index, &
   flags,candidate%epoch_day,candidate%day,candidate%previous_drought,candidate%phase_a_pgass,candidate%day_stats,doy,soil_known,weather
  if(io/=0)goto 900
  if(magic/='B2-VEGETATION-C1 '.or.stored_identity/=identity.or.image/=B2_VEGETATION_IMAGE_ID)goto 900
  status=3
  if(configuration/=source_crc(self).or.kind/=self%kind.or.candidate%epoch_day/=self%epoch_day)goto 900
  if(any(flags<0).or.any(flags>1).or.soil_known<0.or.soil_known>1.or.calendar_index<0)goto 900
  if(.not.all(ieee_is_finite([time,candidate%day,candidate%previous_drought,candidate%phase_a_pgass,candidate%day_stats,weather])))goto 900
  status=4
  call physical%current_time(expected_time,available);if(.not.available)goto 900
  if(lineage/=physical%current_lineage_id().or.revision/=physical%current_revision().or.time/=expected_time)goto 900
  candidate%calendar_index=calendar_index;candidate%pending=flags(1)==1;candidate%active_day=flags(2)==1
  candidate%weather%calendar_day_of_year=doy;candidate%weather%grass_soil_temperature_available=soil_known==1
  candidate%weather%grass_soil_temperature_c=weather(1);candidate%weather%minimum_temperature=weather(2)
  candidate%weather%average_temperature=weather(3);candidate%weather%daytime_average_temperature=weather(4)
  candidate%weather%global_radiation=weather(5);candidate%weather%daylength_hours=weather(6)
  candidate%weather%photoperiodic_daylength_hours=weather(7);candidate%weather%sinld=weather(8);candidate%weather%cosld=weather(9)
  candidate%weather%diffuse_perpendicular_radiation=weather(10);candidate%weather%daily_sine_solar_elevation_integral=weather(11)
  candidate%weather%co2_efficiency_factor=weather(12);candidate%weather%co2_amax_factor=weather(13)
  status=5
  if(flags(3)==1)then
   if(calendar_index<1.or.(kind/=1.and.kind/=3))goto 900
   if(kind==3)then
    call read_b2_grass_owner_packet(trim(self%directory)//'/grass_owners.in',self%rates,self%dz,parameters,initial,io)
   else
    call read_b2_annual_owner_packet(trim(self%directory)//'/annual_owners.in',self%rates,self%dz,int(calendar_index,int64),parameters,initial,candidate%annual,io)
   endif
   if(io/=0)goto 900
   call candidate%bridge%read_stream(u,parameters,io)
   if(io/=0)then;status=1000+io;goto 900;endif
  else
   if(candidate%pending.or.(calendar_index/=0.and.(kind==1.or.kind==3)))goto 900
  endif
  status=6
  inquire(unit=u,pos=position);if(position/=nbytes-8+1)goto 900
  select type(self)
  type is(b2_vegetation_column_owner_t)
   self=candidate
  end select
  status=0
900 close(u)
 end subroutine
 integer function b2_vegetation_calendar_day(label)result(day)
  character(*),intent(in)::label
  integer::y,m,d,io
  day=0
  if(len_trim(label)<10)return
  read(label(1:4),*,iostat=io)y;if(io/=0)return
  read(label(6:7),*,iostat=io)m;if(io/=0)return
  read(label(9:10),*,iostat=io)d;if(io/=0)return
  day=swap_weather_calendar_day(y,m,d)
 end function
 subroutine initialize_owner(self,directory,dz,hydraulic,cofgen,organic,sand,density,epoch_day,status)
  class(b2_vegetation_column_owner_t),intent(out)::self
  character(*),intent(in)::directory
  real(real64),intent(in)::dz(:),cofgen(:,:),organic(:),sand(:),density(:)
  integer,intent(in)::epoch_day
  type(b110_default_mvg_parameters_t),target,intent(in)::hydraulic
  integer,intent(out)::status
  type(b110_default_mvg_provider_t)::provider
  real(real64),allocatable::x(:),y(:),starts(:),ends(:),theta100(:),theta500(:),theta_gfp(:),k(:),c(:),dk(:)
  real(real64)::v(9),head100,head500,head_gfp
  character(128)::name,start_label,end_label,crop_file
  integer::u,io,count,i,n,code,ctype
  logical::ok,exists
  status=1;n=size(dz)
  if(n<2.or.size(organic)/=n.or.size(sand)/=n.or.size(density)/=n)return
  if(epoch_day<1)return
  self%directory=directory;self%dz=dz;self%epoch_day=real(epoch_day,real64)
  inquire(file=trim(directory)//'/prescribed_crops.in',exist=exists)
  if(exists)then
   call self%prescribed%read(trim(directory)//'/prescribed_crops.in',status)
   if(status/=0)return
   self%kind=2;self%initialized=.true.;return
  endif
  inquire(file=trim(directory)//'/bare.in',exist=exists)
  if(exists)then
   open(newunit=u,file=trim(directory)//'/bare.in',status='old',action='read',iostat=io);if(io/=0)return
   read(u,'(a)',iostat=io)name;if(io/=0)goto 900
   if(trim(name)/='B2_BARE_SOURCE_V1')goto 900
   read(u,*,iostat=io)ctype,code;if(io/=0.or.ctype/=0)goto 900
   if(code/=0.and.code/=1)goto 900
   read(u,'(a)',iostat=io)name;if(io/=iostat_end)goto 900
   self%kind=0;self%initialized=.true.;status=0;goto 900
  endif
  call read_b2_wofost_rate_packet(trim(directory)//'/wofost_rates.in',self%rates,code);if(code/=0)return
  open(newunit=u,file=trim(directory)//'/crop_canopy.in',status='old',action='read',iostat=io);if(io/=0)return
  read(u,'(a)',iostat=io)name;if(io/=0)goto 900
  if(trim(name)/='B2_CROP_CANOPY_V1')goto 900
  read(u,*,iostat=io)self%kind;if(io/=0)goto 900
  if(self%kind/=1.and.self%kind/=3)goto 900
  read(u,*,iostat=io)v;if(io/=0)goto 900
  if(v(8)/=0.or.v(9)/=0)goto 900
  self%ssa=v(1);self%spa=v(2);self%srl=v(3);self%kdir=v(4);self%kdif=v(5);self%rsc=v(6);self%cap_lai_mm=10*v(7)
  read(u,*,iostat=io)head100,head500,head_gfp;if(io/=0)goto 900
  read(u,*,iostat=io)name,count;if(io/=0)goto 900
  if(trim(name)/='CHTB'.or.count<1.or.count>10000)goto 900
  allocate(x(count),y(count))
  do i=1,count
   read(u,*,iostat=io)x(i),y(i);if(io/=0)goto 900
  enddo
  call construct_wofost_rate_table(x,y,self%height,code);if(code/=WOFOST_RATE_TABLE_OK)goto 900
  read(u,*,iostat=io)name,count;if(io/=0)goto 900
  if(trim(name)/='CALENDAR'.or.count<1.or.count>10000)goto 900
  allocate(starts(count),ends(count))
  do i=1,count
   read(u,*,iostat=io)start_label,end_label,crop_file,ctype;if(io/=0)goto 900
   if(ctype/=2)goto 900
   starts(i)=real(b2_vegetation_calendar_day(start_label),real64)
   ends(i)=real(b2_vegetation_calendar_day(end_label),real64)
  enddo
  read(u,'(a)',iostat=io)name;if(io/=iostat_end)goto 900
  call initialize_crop_calendar(starts,ends,self%calendar,code);if(code/=CROP_CAL_OK)goto 900
  call read_b2_micro_root_packet(trim(directory)//'/micro_roots.in',hydraulic,dz,int(v(9)),self%root_template,code)
  if(code/=0)goto 900
  allocate(theta100(n),theta500(n),theta_gfp(n),k(n),c(n),dk(n))
  call bind_b110_default_mvg_provider(provider,hydraulic,1d0)
  call provider%evaluate(spread(head100,1,n),theta100,k,c,dk)
  call provider%evaluate(spread(head500,1,n),theta500,k,c,dk)
  call provider%evaluate(spread(head_gfp,1,n),theta_gfp,k,c,dk)
  call construct_bartholomeus_dataset(cofgen,dz,organic,sand,density,theta100,theta500,theta_gfp,head100,head500, &
   0,self%root_template%oxygen_soil,ok)
  if(.not.ok)goto 900
  self%initialized=.true.;status=0
900 close(u)
 end subroutine
 subroutine prepare_owner_day(self,physical,weather,atmosphere,status)
  class(b2_vegetation_column_owner_t),intent(inout)::self
  type(kernel_committed_state_t),intent(in)::physical
  type(wofost_one_day_forcing_t),intent(in)::weather
  type(b2_surface_request_t),intent(inout)::atmosphere
  integer,intent(out)::status
  type(fmr_wofost_crop_transaction_parameters_t)::parameters
  type(fmr_wofost_crop_transaction_state_t)::initial,crop
  type(wofost_crop_owner_state_t)::owner
  type(b2_vegetation_root_configuration_t)::configuration
  type(wofost_oxygen_respiration_t)::respiration
  type(kernel_checkpoint_t)::checkpoint
  real(real64)::day,hgerm,height_cm,lai
  integer::index,code
  logical::available,active,starts_today,resuming,inactive_resume
  status=1;if(.not.self%initialized)return
  call physical%current_time(day,available);if(.not.available)return
  if(self%kind==2)then
   call self%prescribed%evaluate(floor(day)+self%epoch_day,self%dz,atmosphere,status)
   return
  endif
  if(self%kind==0)then
   configuration=b2_vegetation_root_configuration_t();configuration%drought_switch=0
   atmosphere%root_configuration=configuration;atmosphere%lai=0;atmosphere%cover=0
   atmosphere%canopy_capacity_mm=0;atmosphere%stomatal=0
   atmosphere%transfer_parameters%height_m=0;atmosphere%transfer_parameters%source_height_m=0
   atmosphere%transfer_parameters%lai=0;status=0;return
  endif
  ! Static source calendars have no daily crop window to reopen; they may
  ! refresh at any actual accepted checkpoint time (including midday).
  ! An inactive microscopic calendar likewise has no pending crop window.
  ! Keep its retained integer day while source-calendar selection confirms
  ! inactivity; active crops still require their serialized accepted window.
  resuming=self%pending.and.day>=self%day.and.day<self%day+1d0-1d-10
  inactive_resume=.not.self%pending.and..not.self%active_day.and. &
   day>self%day+1d-10.and.day<self%day+1d0-1d-10
  if(.not.resuming.and..not.inactive_resume.and.abs(day-real(nint(day),real64))>1d-8)return
  if(.not.resuming)then
  if(self%pending)then
   call finish_pending_annual(self,physical,weather,code);if(code/=0)return
  endif
  call self%calendar%select_at(day+self%epoch_day,index,active,starts_today,code)
  if(code/=CROP_CAL_OK.and.code/=CROP_CAL_OUTSIDE)return
  if(inactive_resume.and.active)return
  self%active_day=active;self%day=real(floor(day),real64)
  if(.not.inactive_resume)then
   self%weather=weather;self%day_stats=0
  endif
  if(.not.active)then
   configuration=b2_vegetation_root_configuration_t();configuration%drought_switch=0
   atmosphere%root_configuration=configuration;atmosphere%lai=0;atmosphere%cover=0
   atmosphere%canopy_capacity_mm=0;atmosphere%stomatal=0
   atmosphere%transfer_parameters%height_m=0;atmosphere%transfer_parameters%source_height_m=0
   atmosphere%transfer_parameters%lai=0;status=0;return
  endif
  if(index/=self%calendar_index)then
   if(.not.starts_today)return
   if(self%kind==3)then
    call read_b2_grass_owner_packet(trim(self%directory)//'/grass_owners.in',self%rates,self%dz,parameters,initial,code)
   else
    call read_b2_annual_owner_packet(trim(self%directory)//'/annual_owners.in',self%rates,self%dz,int(index,int64),parameters,initial,self%annual,code)
    if(code/=0)return
    call sample_b2_kernel_germination_head(physical,self%annual%germination_depth_cm,hgerm,code);if(code/=0)return
    call read_b2_annual_owner_packet(trim(self%directory)//'/annual_owners.in',self%rates,self%dz,int(index,int64),parameters,initial,self%annual, &
     code,weather%average_temperature,hgerm)
   endif
   if(code/=0)return
   call self%bridge%initialize(initial,parameters,10000_int64+int(index,int64),day,code);if(code/=0)return
   self%calendar_index=index;self%previous_drought=0
  endif
  call physical%capture_checkpoint(checkpoint,available);if(.not.available)return
  call self%bridge%open_day(checkpoint,day+1,code);if(code/=0)return
  self%pending=.true.
  endif ! Native restart keeps the existing accepted window and daily weather.
  call self%bridge%snapshot_crop(crop,available);if(.not.available)return
  call crop%snapshot_owner(owner,available);if(.not.available)return
  call bind_b2_current_adaptive_crop_roots(crop,self%root_template,self%dz,self%srl,configuration,code)
  if(code/=0)return
  configuration%previous_drought_factor=self%previous_drought
  if(owner%crop_is_emerged())then
   call prepare_b2_crop_day_respiration(crop,self%rates,self%weather,self%day,self%ssa,self%spa,respiration,self%phase_a_pgass,code)
   if(code/=0)return
   call bind_b2_native_oxygen_respiration(respiration,configuration,code);if(code/=0)return
   configuration%atmospheric_oxygen_kg_m3=b2_source_atmospheric_oxygen(self%weather%average_temperature)
   call owner%derive_actual_leaf_area_index(self%ssa,self%spa,lai,code);if(code/=WOFOST_CROP_OWNER_OK)return
   call self%height%evaluate(owner%current_development_stage(),height_cm,code);if(code/=WOFOST_RATE_TABLE_OK)return
   atmosphere%lai=lai
   ! B2 physical green-cover closure reuses the original SWCF=2 Beer law
   ! with source extinction coefficients and accepted native LAI. Original
   ! SWCF=1 CFTB is an ET/crop coefficient (potentially >1), not a green-area
   ! fraction; that legacy ET branch is not replayed as physical B2 cover.
   atmosphere%cover=1d0-exp(-self%kdir*self%kdif*lai)
   atmosphere%canopy_capacity_mm=self%cap_lai_mm*lai
   atmosphere%stomatal=0
   if(lai>0)atmosphere%stomatal=self%rsc/(lai/(.3d0*lai+1.2d0))
   atmosphere%transfer_parameters%height_m=height_cm/100
   atmosphere%transfer_parameters%source_height_m=(2d0/3+.123d0)*height_cm/100
  else
   configuration%drought_switch=0;configuration%oxygen_switch=0
   atmosphere%lai=0;atmosphere%cover=0;atmosphere%canopy_capacity_mm=0;atmosphere%stomatal=0
   atmosphere%transfer_parameters%height_m=0;atmosphere%transfer_parameters%source_height_m=0
  endif
  self%rooted_nodes=configuration%rooted_nodes
  atmosphere%root_configuration=configuration;atmosphere%transfer_parameters%lai=atmosphere%lai
  status=0
 end subroutine
 subroutine bind_owner_interval_root_history(self,atmosphere,status)
  class(b2_vegetation_column_owner_t),intent(in)::self
  type(b2_surface_request_t),intent(inout)::atmosphere
  integer,intent(out)::status
  status=1;if(.not.self%initialized)return
  status=0
  if((self%kind/=1.and.self%kind/=3).or..not.self%active_day)return
  status=1;if(.not.self%pending.or..not.allocated(atmosphere%root_configuration))return
  ! Carry is published only by admit_interval after the physical/crop guards.
  ! Bind once before a new immutable trial, never from a rejected candidate.
  atmosphere%root_configuration%previous_drought_factor=self%previous_drought
  status=0
 end subroutine
 subroutine admit_owner_interval(self,before,after,surface,seconds,status)
  class(b2_vegetation_column_owner_t),intent(inout)::self
  type(kernel_checkpoint_t),intent(in)::before
  type(kernel_committed_state_t),intent(in)::after
  type(b2_surface_result_t),intent(in)::surface
  real(real64),intent(in)::seconds
  integer,intent(out)::status
  real(real64),allocatable::potential(:),reduction(:)
  real(real64)::t0,t1,tp,ta,oxygen,drought
  integer::n,k
  logical::available,clipped
  status=1;n=size(self%dz)
  if(.not.surface%produced.or.seconds<=0)return
  if(self%kind==2)then
   status=0;return
  endif
  if(.not.self%active_day)then
   if(surface%transpiration_mm/=0.or.surface%potential_transpiration_mm/=0)return
   status=0;return
  endif
  if(.not.self%pending)return
  call before%current_time(t0,available);if(.not.available)return
  call after%current_time(t1,available);if(.not.available)return
  tp=surface%potential_transpiration_mm*8640d0/seconds;ta=surface%transpiration_mm*8640d0/seconds
  allocate(potential(n),reduction(n));potential=0;reduction=0;oxygen=1;drought=self%previous_drought;clipped=.false.
  if(allocated(surface%root_diagnostics%potential_root_sink))then
   potential=surface%root_diagnostics%potential_root_sink;reduction=surface%root_diagnostics%root_sink_reduction
   drought=surface%root_diagnostics%drought_factor;clipped=surface%root_diagnostics%source_clipped_reduction
   if(allocated(surface%root_diagnostics%oxygen_factor))then
    k=self%rooted_nodes
    if(k>0)oxygen=surface%root_diagnostics%oxygen_factor(k)
   endif
  else if(tp/=0.or.ta/=0)then
   return
  endif
  call self%bridge%admit_physical_interval(before,after,t0,t1,ta,tp,oxygen,drought,potential,reduction, &
   surface%root_sink_cm_day,clipped,status)
  if(status==0)then
   self%previous_drought=drought
   self%day_stats=self%day_stats+[surface%potential_transpiration_mm/10,surface%transpiration_mm/10, &
    oxygen*seconds/86400d0,drought*seconds/86400d0,surface%root_diagnostics%drought_loss*seconds/86400d0, &
    surface%root_diagnostics%oxygen_loss*seconds/86400d0,surface%root_diagnostics%frost_loss*seconds/86400d0]
  endif
 end subroutine
 subroutine finish_owner_active_day(self,status,physical)
  class(b2_vegetation_column_owner_t),intent(inout)::self
  integer,intent(out)::status
  type(kernel_committed_state_t),intent(in),optional::physical
  type(fmr_wofost_crop_transaction_state_t)::crop
  type(wofost_crop_owner_state_t)::owner
  logical::available
  status=0
  if(self%kind==0.or.self%kind==2)return
  if(.not.self%active_day.or..not.self%pending)return
  call self%bridge%snapshot_crop(crop,available);if(.not.available)then;status=1;return;endif
  call crop%snapshot_owner(owner,available);if(.not.available)then;status=1;return;endif
  if(self%kind==1)then
   ! Preserve the source pre-emergence/current-morning germination ordering.
   ! An already-emerged crop instead closes its complete ACCEPTED day now:
   ! the existing active lifecycle path uses retained day weather, not the
   ! following morning's weather. This makes endpoint/cold receipts complete
   ! and pending=false prevents the next morning from advancing it twice.
   if(.not.owner%crop_is_emerged().or..not.present(physical))return
   call finish_pending_annual(self,physical,self%weather,status)
   return
  endif
  call self%bridge%finish_day(self%weather,status)
  if(status==0)then
   self%pending=.false.
   call capture_daily_completion(self)
  endif
 end subroutine
 subroutine finish_pending_annual(self,physical,current_weather,status)
  class(b2_vegetation_column_owner_t),intent(inout)::self
  type(kernel_committed_state_t),intent(in)::physical
  type(wofost_one_day_forcing_t),intent(in)::current_weather
  integer,intent(out)::status
  type(fmr_wofost_crop_transaction_state_t)::crop
  type(crop_daily_lifecycle_candidate_t)::plan
  type(crop_germination_candidate_t)::germination
  integer(int64)::revision
  real(real64)::head
  integer::code
  logical::available,emerge,active
  status=1;if(self%kind/=1)return
  call self%bridge%snapshot_crop(crop,available);if(.not.available)return
  call sample_b2_kernel_germination_head(physical,self%annual%germination_depth_cm,head,code);if(code/=0)return
  call propose_b2_annual_lifecycle(crop,self%annual,head,current_weather%average_temperature,plan,germination,revision,emerge,active,code)
  if(code/=0)return
  if(active)then
   call self%bridge%finish_day(self%weather,status,active_expected_revision=revision)
  else if(emerge)then
   call self%bridge%finish_day(self%weather,status,active_expected_revision=revision,emergence_dry_weight=self%annual%emergence_dry_weight)
  else
   call self%bridge%finish_day(current_weather,status,lifecycle_plan=plan,lifecycle_germination=germination,lifecycle_expected_revision=revision)
  endif
  if(status==0)then
   self%pending=.false.
   call capture_daily_completion(self)
  endif
 end subroutine
 subroutine capture_daily_completion(self)
  class(b2_vegetation_column_owner_t),intent(inout)::self
  logical::available
  call self%bridge%snapshot_crop(self%completed_crop,available)
  self%completed_available=available
  call self%bridge%snapshot_daily_rates(self%completed_rates,available)
  self%completed_day=self%day+1;self%completed_stats=self%day_stats
 end subroutine
 subroutine snapshot_owner_daily_completion(self,crop,rates,stats,day,available)
  class(b2_vegetation_column_owner_t),intent(in)::self
  type(fmr_wofost_crop_transaction_state_t),intent(out)::crop
  type(wofost_one_day_rate_packet_t),intent(out)::rates
  real(real64),intent(out)::stats(7),day
  logical,intent(out)::available
  available=self%completed_available;crop=self%completed_crop;rates=self%completed_rates
  stats=self%completed_stats;day=self%completed_day
 end subroutine
 subroutine snapshot_owner_crop(self,crop,available)
  class(b2_vegetation_column_owner_t),intent(in)::self
  type(fmr_wofost_crop_transaction_state_t),intent(out)::crop
  logical,intent(out)::available
  call self%bridge%snapshot_crop(crop,available)
 end subroutine
 subroutine snapshot_owner_daily_rates(self,rates,stats,available)
  class(b2_vegetation_column_owner_t),intent(in)::self
  type(wofost_one_day_rate_packet_t),intent(out)::rates
  real(real64),intent(out)::stats(7)
  logical,intent(out)::available
  stats=self%day_stats
  call self%bridge%snapshot_daily_rates(rates,available)
 end subroutine
end module
