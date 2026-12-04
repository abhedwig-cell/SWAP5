program fixed_crop_mapping_case
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_crop_fixed_forcing_view
  use mod_crop_fixed_phenology,only:fixed_crop_parameters_t,fixed_crop_state_t,initialize_fixed_crop,propose_fixed_crop_day,FIXED_CROP_OK
  use original_fixed_crop_forcing
  implicit none
  type(fixed_crop_forcing_parameters_t)::p
  type(fixed_crop_parameters_t)::development
  type(fixed_crop_state_t)::state,candidate
  type(fixed_crop_forcing_view_t)::view
  type(original_fixed_crop_forcing_t)::calendar,cold
  type(fixed_crop_forcing_view_t)::cold_view
  real(real64)::etref,cold_etref
  character(1024)::weather_prefix
  integer(int64)::header(16),root_header(12),demand_header(8),count,oracle_header(3)
  real(real64)::values(11),root_values(12),demand_values(21),oracle(9),maximum
  real(real64),allocatable::cf(:,:),leaf(:,:),depth(:,:),density(:,:),z(:),dz(:),root(:),reference_root(:)
  integer::u,status,j
  character(1024)::packet,grid,root_packet,demand_packet,proposal,output,mode
  call get_command_argument(1,mode);call get_command_argument(2,packet);call get_command_argument(3,grid)
  call get_command_argument(4,root_packet);call get_command_argument(5,demand_packet)
  call get_command_argument(6,proposal);call get_command_argument(7,output)
  call get_command_argument(8,weather_prefix)
  open(newunit=u,file=trim(packet),access='stream',form='unformatted',status='old',action='read')
  read(u)header,values
  allocate(cf(2,header(13)),leaf(2,header(14)),depth(2,header(15)),density(2,header(16)))
  read(u)cf,leaf,depth,density;close(u)
  open(newunit=u,file=trim(grid),access='stream',form='unformatted',status='old',action='read')
  read(u)count;allocate(z(count),dz(count));read(u)z,dz;close(u)
  open(newunit=u,file=trim(root_packet),access='stream',form='unformatted',status='old',action='read')
  read(u)root_header,root_values;allocate(root(root_header(2)+1));read(u)root;close(u)
  open(newunit=u,file=trim(demand_packet),access='stream',form='unformatted',status='old',action='read')
  read(u)demand_header,demand_values;close(u)
  development%development_mode=int(header(1));development%cycle_days=int(header(2));development%base_temperature_c=values(11)
  call construct_fixed_crop_forcing_parameters(development,values(1),values(4),values(2),values(3), &
    cf(1,:),cf(2,:),leaf(1,:),leaf(2,:),depth(1,:),depth(2,:),density(1,:),density(2,:),p,status)
  call require(status==FIXED_FORCING_OK.and.p%ready(),'existing fixed crop parameter composition')
  call initialize_fixed_crop(p%phenology(),state,status);call require(status==FIXED_CROP_OK,'existing fixed phenology owner')
  if(trim(mode)=='day'.or.trim(mode)=='calendar')then
    open(newunit=u,file=trim(proposal),access='stream',form='unformatted',status='old',action='read')
    read(u)oracle_header,oracle;allocate(reference_root(oracle_header(1)+1));read(u)reference_root;close(u)
    call require(all(oracle_header(2:3)==header(1:2)),'original forecast uses same IDEV/LCC')
    call propose_fixed_crop_day(p%phenology(),state,oracle(8),candidate,status)
    call require(status==FIXED_CROP_OK.and.state%completed_days==0,'day proposal preserves biological origin')
    state=candidate
  endif
  call evaluate_fixed_crop_forcing_view(p,state,.true.,z-.5d0*dz,view,status)
  call require(status==FIXED_FORCING_OK.and.view%valid,'fixed crop forcing view')
  if(trim(mode)=='calendar')then
    call read_original_fixed_crop_forcing(trim(packet),trim(weather_prefix),35795d0,calendar,status)
    call require(status==0,'original fixed crop calendar construction')
    cold=calendar
    call resolve_original_fixed_crop_day(calendar,0d0,z-.5d0*dz,view,etref,status)
    call require(status==0.and.calendar%crop%completed_days==0,'initial calendar day')
    call near(etref,demand_values(1),'original source initial reference ET')
    call resolve_original_fixed_crop_day(calendar,.8665d0,z-.5d0*dz,view,etref,status)
    call require(status==0.and.calendar%crop%completed_days==0,'rain transition does not advance crop')
    call resolve_original_fixed_crop_day(calendar,1d0,z-.5d0*dz,view,etref,status)
    call require(status==0.and.calendar%crop%completed_days==1,'one biological day at exact boundary')
    call resolve_original_fixed_crop_day(cold,1d0,z-.5d0*dz,cold_view,cold_etref,status)
    call require(status==0.and.cold%crop%completed_days==1,'cold reconstructs immutable fixed development')
    call require(view%development_stage==cold_view%development_stage.and.etref==cold_etref.and. &
      view%canopy_capacity_cm==cold_view%canopy_capacity_cm.and. &
      all(view%cumulative_root_fraction==cold_view%cumulative_root_fraction),'warm/cold daily forcing exact')
    call resolve_original_fixed_crop_day(calendar,1d0,z-.5d0*dz,view,etref,status)
    call require(status==0.and.calendar%crop%completed_days==1,'same-clock retry does not double-advance crop')
    call resolve_original_fixed_crop_day(calendar,2d0,z-.5d0*dz,cold_view,cold_etref,status)
    call require(status/=0.and.calendar%crop%completed_days==1.and..not.cold_view%valid,'unsupported next day fails without publishing state')
    call resolve_original_fixed_crop_day(calendar,0d0,z-.5d0*dz,cold_view,cold_etref,status)
    call require(status/=0.and.calendar%crop%completed_days==1.and..not.cold_view%valid,'rewind fails without changing crop')
  endif
  if(trim(mode)=='day'.or.trim(mode)=='calendar')then
    call near(view%development_stage,oracle(1),'original proposed DVS')
    call near(view%leaf_area_index,oracle(2),'original proposed LAI')
    call near(view%canopy%crop_factor,oracle(3),'original proposed crop factor')
    call near(view%canopy_capacity_cm,oracle(4),'original proposed capacity')
    call near(view%root_depth_cm,oracle(5),'original proposed root depth')
    call require(view%rooted_nodes==int(oracle_header(1)),'original proposed rooted nodes')
    maximum=maxval(abs(view%cumulative_root_fraction-reference_root))
    do j=1,size(reference_root)
      call near(view%cumulative_root_fraction(j),reference_root(j),'original proposed static root profile')
    enddo
  else
    call near(view%development_stage,demand_values(15),'source initial DVS')
    call near(view%leaf_area_index,demand_values(14),'source initial LAI')
    call near(view%canopy%vegetation_cover_fraction,demand_values(4),'source initial cover')
    call near(view%canopy%crop_factor,demand_values(5),'source initial crop factor')
    call near(view%canopy_capacity_cm,demand_values(12),'source initial capacity')
    call near(view%root_depth_cm,root_values(2),'source initial root depth')
    call require(view%rooted_nodes==int(root_header(2)),'source initial rooted nodes')
    maximum=maxval(abs(view%cumulative_root_fraction-root))
    do j=1,size(root)
      call near(view%cumulative_root_fraction(j),root(j),'source initial static root profile')
    enddo
  endif
  open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new',action='write')
  write(u)state%completed_days,view%development_stage,view%leaf_area_index,view%canopy%vegetation_cover_fraction, &
    view%canopy%crop_factor,view%canopy_capacity_cm,view%root_depth_cm,view%rooted_nodes,view%cumulative_root_fraction
  close(u)
  write(*,*)'ORIGINAL_FIXED_CROP_MAPPING_PASS ',trim(mode),maximum,view%development_stage,view%leaf_area_index
contains
  subroutine near(actual,expected,message)
    real(real64),intent(in)::actual,expected
    character(*),intent(in)::message
    call require(abs(actual-expected)<=8d0*epsilon(1d0)*max(1d-6,abs(expected)),message)
  end subroutine
  subroutine require(ok,message)
    logical,intent(in)::ok
    character(*),intent(in)::message
    if(.not.ok)then
      write(*,*)'ORIGINAL_FIXED_CROP_MAPPING_FAIL ',message
      error stop 1
    endif
  end subroutine
end program
