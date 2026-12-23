! Source prescribed vegetation: original calendar, native fixed phenology,
! native AFGEN tables and native root profile. No photosynthesis is invented.
module mod_b2_prescribed_vegetation_packet
 use iso_fortran_env,only:real64,iostat_end
 use mod_crop_fixed_phenology
 use mod_crop_rotation_calendar
 use mod_wofost_rate_table
 use mod_crop_root_profile_static
 use mod_b2_vegetation_root_composition
 use mod_b2_shared_surface_energy,only:b2_surface_request_t
 use mod_swap_daily_weather_file_adapter,only:swap_weather_calendar_day
 implicit none
 private
 type::prescribed_crop_t
  type(fixed_crop_parameters_t)::development
  type(wofost_rate_table_t)::leaf,height,density
  type(b2_vegetation_root_configuration_t)::roots
  real(real64)::root_depth=0,kdir=0,kdif=0,rsc=0,capacity_cm=0
 end type
 type,public::b2_prescribed_vegetation_t
  private
  type(prescribed_crop_t),allocatable::crop(:)
  type(crop_calendar_t)::calendar
  real(real64),allocatable::starts(:)
 contains
  procedure::read=>read_prescribed
  procedure::evaluate=>evaluate_prescribed
 end type
contains
 integer function ordinal(text)result(day)
  character(*),intent(in)::text
  integer::y,m,d,s
  day=0
  if(len_trim(text)/=10)return
  read(text(1:4),*,iostat=s)y;if(s/=0)return
  read(text(6:7),*,iostat=s)m;if(s/=0)return
  read(text(9:10),*,iostat=s)d;if(s/=0)return
  day=swap_weather_calendar_day(y,m,d)
 end function
 subroutine read_prescribed(self,path,status)
  class(b2_prescribed_vegetation_t),intent(out)::self
  character(*),intent(in)::path
  integer,intent(out)::status
  character(128)::name,first,last
  integer::u,s,n,i,idev,lcc,drought,oxygen,frost,code
  real(real64)::rdi,rdc,rri
  real(real64),allocatable::ends(:)
  status=1
  open(newunit=u,file=path,status='old',action='read',iostat=s);if(s/=0)return
  read(u,'(a)',iostat=s)name;if(s/=0)goto 900
  if(trim(name)/='B2_PRESCRIBED_CROPS_V1')goto 900
  read(u,*,iostat=s)n;if(s/=0.or.n<1.or.n>10000)goto 900
  allocate(self%crop(n),self%starts(n),ends(n))
  do i=1,n
   read(u,*,iostat=s)first,last;if(s/=0)goto 900
   self%starts(i)=real(ordinal(first),real64);ends(i)=real(ordinal(last),real64)
   read(u,*,iostat=s)idev,lcc,rdi,rdc,rri,drought,oxygen,frost;if(s/=0)goto 900
   if(idev/=1.or.rdi/=rdc.or.rri/=0.or.rdi<=0.or.drought/=1.or.oxygen/=0)goto 900
   if(frost/=0.and.frost/=1)goto 900
   associate(c=>self%crop(i))
    c%development%development_mode=idev;c%development%cycle_days=lcc;c%root_depth=rdi
    c%roots%drought_switch=drought;c%roots%oxygen_switch=oxygen;c%roots%frost_switch=frost
    read(u,*,iostat=s)c%kdir,c%kdif,c%rsc,c%capacity_cm;if(s/=0)goto 900
    read(u,*,iostat=s)c%roots%feddes%hlim3h,c%roots%feddes%hlim3l,c%roots%feddes%hlim4, &
     c%roots%feddes%adcrh,c%roots%feddes%adcrl
    if(s/=0)goto 900
    call table('RDCTB',c%density);if(s/=0)goto 900
    call table('LAITB',c%leaf);if(s/=0)goto 900
    call table('CHTB',c%height);if(s/=0)goto 900
   end associate
  enddo
  read(u,'(a)',iostat=s)name;if(s/=iostat_end)goto 900
  call initialize_crop_calendar(self%starts,ends,self%calendar,code);if(code/=CROP_CAL_OK)goto 900
  status=0
900 close(u)
 contains
  subroutine table(expected,value)
   character(*),intent(in)::expected
   type(wofost_rate_table_t),intent(out)::value
   character(128)::name
   real(real64),allocatable::x(:),y(:)
   integer::count,j,code
   read(u,*,iostat=s)name,count;if(s/=0)return
   if(trim(name)/=expected.or.count<1.or.count>10000)then;s=1;return;endif
   allocate(x(count),y(count))
   do j=1,count
    read(u,*,iostat=s)x(j),y(j);if(s/=0)return
   enddo
   call construct_wofost_rate_table(x,y,value,code);if(code/=WOFOST_RATE_TABLE_OK)s=1
  end subroutine
 end subroutine
 subroutine evaluate_prescribed(self,day,dz,atmosphere,status)
  class(b2_prescribed_vegetation_t),intent(in)::self
  real(real64),intent(in)::day,dz(:)
  type(b2_surface_request_t),intent(inout)::atmosphere
  integer,intent(out)::status
  type(fixed_crop_state_t)::state,next
  type(b2_vegetation_root_configuration_t)::roots
  real(real64),allocatable::zbottom(:)
  real(real64)::lai,height_cm
  integer::i,j,index,code
  logical::active,begins
  status=1
  call self%calendar%select_at(day,index,active,begins,code)
  if(code/=CROP_CAL_OK.and.code/=CROP_CAL_OUTSIDE)return
  if(.not.active)then
   roots%drought_switch=0;atmosphere%root_configuration=roots
   atmosphere%lai=0;atmosphere%cover=0;atmosphere%canopy_capacity_mm=0;atmosphere%stomatal=0
   atmosphere%transfer_parameters%height_m=0;atmosphere%transfer_parameters%source_height_m=0
   atmosphere%transfer_parameters%lai=0;status=0;return
  endif
  associate(c=>self%crop(index))
   call initialize_fixed_crop(c%development,state,code);if(code/=FIXED_CROP_OK)return
   do j=1,int(day-self%starts(index))
    call propose_fixed_crop_day(c%development,state,0d0,next,code);if(code/=FIXED_CROP_OK)return
    state=next
   enddo
   call c%leaf%evaluate(state%development_stage,lai,code);if(code/=WOFOST_RATE_TABLE_OK)return
   call c%height%evaluate(state%development_stage,height_cm,code);if(code/=WOFOST_RATE_TABLE_OK)return
   roots=c%roots;roots%feddes%active_nodes=size(dz)
   allocate(zbottom(size(dz)))
   do i=1,size(dz)
    zbottom(i)=-sum(dz(:i))
   enddo
   call materialize_static_root_profile(c%density,zbottom,c%root_depth,c%root_depth,roots%rooted_nodes, &
    roots%root_cumulative_fraction,code)
   if(code/=CROP_ROOT_PROFILE_OK)return
   roots%feddes_request%rooted_nodes=roots%rooted_nodes
   roots%feddes_request%cumulative_root_fraction=roots%root_cumulative_fraction
   atmosphere%root_configuration=roots;atmosphere%lai=lai
   atmosphere%cover=1d0-exp(-c%kdir*c%kdif*lai);atmosphere%canopy_capacity_mm=10*c%capacity_cm*lai
   atmosphere%stomatal=0
   if(lai>0)atmosphere%stomatal=c%rsc/(lai/(.3d0*lai+1.2d0))
   atmosphere%transfer_parameters%height_m=height_cm/100
   atmosphere%transfer_parameters%source_height_m=(2d0/3+.123d0)*height_cm/100
   atmosphere%transfer_parameters%lai=lai
  end associate
  status=0
 end subroutine
end module
