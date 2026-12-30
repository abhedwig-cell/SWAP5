! COMPONENT_ONLY_OBSERVATION: detached data, never a restart/admission owner.
module mod_b2_checkpoint_observation
 use iso_fortran_env,only:int8,int64,real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_interval_state,only:b2_interval_state_t,b2_crc64
 use mod_b2_restart_file,only:read_b2_restart,B2_RESTART_OK
 use mod_b2_winter_state,only:b2_winter_state_t,read_b2_winter_restart,B2_WS_OK
 use mod_joint_soil_tissue_state120,only:sha256120
 implicit none
 private
 integer,parameter,public::B2_OBS_OK=0,B2_OBS_INPUT=1,B2_OBS_HASH=2,B2_OBS_CRC=3, &
  B2_OBS_NATIVE=4,B2_OBS_HEADER=5,B2_OBS_COHERENCE=6
 type,public::b2_checkpoint_observation_t
  character(32)::scope='COMPONENT_ONLY_OBSERVATION'
  logical::available=.false.,crop_body_available=.false.
  character(64)::recorded_case='',recorded_image=''
  integer(int64)::recorded_steps=0,recorded_lineage=0,recorded_crop_source_crc=0
  real(real64)::time_seconds=0,pond_cm=0,gwl_cm=0,boesten_cm(2)=0
  real(real64)::ground_phase(4)=0,canopy_phase(4)=0 ! Lmm, Imm, Celsius, snowImm
  real(real64),allocatable::head_cm(:),total_theta(:),soil_c(:),liquid_theta(:),ice_theta(:)
 end type
 public::observe_b2_checkpoint_files
contains
 logical function hex64(s)result(ok)
  character(*),intent(in)::s
  ok=len_trim(s)==64
  if(ok)ok=verify(s,'0123456789abcdefABCDEF')==0
 end function
 subroutine authenticate(path,expected_sha,status)
  character(*),intent(in)::path,expected_sha
  integer,intent(out)::status
  integer(int8),allocatable::bytes(:)
  integer(int64)::stored
  integer::u,n,io
  status=B2_OBS_INPUT
  if(.not.hex64(expected_sha))return
  open(newunit=u,file=path,status='old',access='stream',form='unformatted',action='read',iostat=io)
  if(io/=0)return
  inquire(unit=u,size=n)
  if(n<8.or.n>24000192)then;close(u);return;endif
  allocate(bytes(n));read(u,iostat=io)bytes;close(u)
  if(io/=0)return
  status=B2_OBS_HASH
  if(sha256120(bytes)/=expected_sha)return
  stored=transfer(bytes(n-7:n),stored)
  status=B2_OBS_CRC
  if(b2_crc64(bytes(:n-8))/=stored)return
  status=B2_OBS_OK
 end subroutine
 subroutine authenticate_source(path,expected_sha,status)
  character(*),intent(in)::path,expected_sha
  integer,intent(out)::status
  integer(int8),allocatable::bytes(:)
  integer::u,n,io
  status=B2_OBS_INPUT
  if(.not.hex64(expected_sha))return
  open(newunit=u,file=path,status='old',access='stream',form='unformatted',action='read',iostat=io)
  if(io/=0)return
  inquire(unit=u,size=n)
  if(n<1.or.n>268435456)then;close(u);return;endif
  allocate(bytes(n));read(u,iostat=io)bytes;close(u)
  if(io/=0)return
  status=B2_OBS_HASH
  if(sha256120(bytes)/=expected_sha)return
  status=B2_OBS_OK
 end subroutine
 subroutine observe_b2_checkpoint_files(paths,hashes,expected_case,expected_image,expected_configuration, &
  source_paths,source_hashes,observation,status)
  character(*),intent(in)::paths(4),hashes(4),expected_case,expected_image
  integer(int64),intent(in)::expected_configuration
  character(*),intent(in)::source_paths(:),source_hashes(:)
  type(b2_checkpoint_observation_t),intent(out)::observation
  integer,intent(out)::status
  type(b2_checkpoint_observation_t)::local
  type(b2_interval_state_t)::soil
  type(b2_winter_state_t)::winter,canopy
  character(17)::magic
  character(64)::recorded_case,recorded_image
  integer(int64)::source_crc,lineage,revision
  real(real64)::crop_physical_days
  integer::i,u,io,code,n
  observation=b2_checkpoint_observation_t();status=B2_OBS_INPUT
  if(.not.hex64(expected_case).or..not.hex64(expected_image))return
  if(size(source_paths)/=size(source_hashes).or.size(source_paths)<1)return
  do i=1,size(source_paths)
   call authenticate_source(source_paths(i),source_hashes(i),status)
   if(status/=B2_OBS_OK)return
  enddo
  do i=1,4
   call authenticate(paths(i),hashes(i),status)
   if(status/=B2_OBS_OK)return
  enddo
  ! Read ONLY the native fixed crop frontmatter, never its private body/codec.
  ! The unchanged production reader still requires its COMPILED image and a
  ! genuine physical kernel. This observation API has neither capability.
  status=B2_OBS_HEADER
  open(newunit=u,file=paths(4),status='old',access='stream',form='unformatted',action='read',iostat=io)
  if(io/=0)return
  read(u,iostat=io)magic,recorded_case,recorded_image,source_crc,lineage,revision,crop_physical_days
  close(u)
  if(io/=0)return
  if(magic/='B2-VEGETATION-C1 '.or.recorded_case/=expected_case.or.recorded_image/=expected_image)return
  if(lineage<=0.or.revision<0)return
  if(.not.ieee_is_finite(crop_physical_days).or.crop_physical_days<0)return
  call read_b2_restart(paths(1),expected_case,soil,code,expected_configuration)
  status=B2_OBS_NATIVE;if(code/=B2_RESTART_OK)return
  call read_b2_winter_restart(paths(2),expected_case,winter,code)
  if(code/=B2_WS_OK)return
  call read_b2_winter_restart(paths(3),expected_case,canopy,code)
  if(code/=B2_WS_OK)return
  status=B2_OBS_COHERENCE;n=soil%water%active_nodes
  if(winter%accepted_steps/=soil%accepted_steps.or.canopy%accepted_steps/=soil%accepted_steps)return
  if(winter%time_seconds/=soil%time_seconds.or.canopy%time_seconds/=soil%time_seconds)return
  if(size(winter%ice_theta)/=n.or.size(canopy%ice_theta)/=n)return
  if(any(winter%liquid_theta/=canopy%liquid_theta).or.any(winter%ice_theta/=canopy%ice_theta))return
  if(any(abs(winter%liquid_theta+winter%ice_theta-soil%water%water_content)>1d-12))return
  if(canopy%surface%water%liquid+canopy%surface%water%ice/=soil%canopy_storage_mm)return
  if(canopy%surface%water%temperature/=soil%canopy_temperature_c)return
  if(revision/=soil%accepted_steps.or.crop_physical_days/=soil%time_seconds/86400d0)return
  local%recorded_case=recorded_case;local%recorded_image=recorded_image
  local%recorded_steps=soil%accepted_steps;local%recorded_lineage=lineage
  local%recorded_crop_source_crc=source_crc;local%time_seconds=soil%time_seconds
  local%pond_cm=soil%water%ponding_depth;local%gwl_cm=soil%water%groundwater_level
  local%boesten_cm=[soil%boesten%spev,soil%boesten%saev]
  local%head_cm=soil%water%pressure_head;local%total_theta=soil%water%water_content
  local%soil_c=soil%soil_temperature_c;local%liquid_theta=winter%liquid_theta;local%ice_theta=winter%ice_theta
  local%ground_phase=[winter%surface%water%liquid,winter%surface%water%ice, &
   winter%surface%water%temperature,winter%surface%snow_ice]
  local%canopy_phase=[canopy%surface%water%liquid,canopy%surface%water%ice, &
   canopy%surface%water%temperature,canopy%surface%snow_ice]
  local%available=.true.;observation=local;status=B2_OBS_OK
 end subroutine
end module
