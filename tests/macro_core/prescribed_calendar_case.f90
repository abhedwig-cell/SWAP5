program prescribed_calendar_case
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  use mod_crop_prescribed_fixed_calendar
  use mod_crop_rotation_calendar
  use original_fixed_crop_forcing
  implicit none
  type(original_fixed_crop_forcing_t)::first,second
  type(prescribed_fixed_calendar_t)::plan,cold,bad
  type(crop_calendar_t)::calendar
  type(prescribed_fixed_day_view_t)::view,other
  integer::u,s,i,j,age,n
  integer(int64)::days(4),rows(2)
  real(real64)::starts(2),ends(2),expected(5),nan
  real(real64),allocatable::z(:),dz(:),root(:)
  integer(int64)::count
  character(1024)::first_packet,second_packet,dates,grid,history,weather,output
  call get_command_argument(1,first_packet);call get_command_argument(2,second_packet)
  call get_command_argument(3,dates);call get_command_argument(4,grid);call get_command_argument(5,history)
  call get_command_argument(6,weather);call get_command_argument(7,output)
  call read_original_fixed_crop_forcing(trim(first_packet),trim(weather),35795d0,first,s)
  call require(s==0,'first source crop packet')
  call read_original_fixed_crop_forcing(trim(second_packet),trim(weather),35795d0,second,s)
  call require(s==0.and.second%parameters%ready(),'second source crop packet')
  open(newunit=u,file=trim(dates),access='stream',form='unformatted',status='old');read(u)days;close(u)
  starts=real(days(1:4:2),real64);ends=real(days(2:4:2),real64)
  call initialize_crop_calendar(starts,ends,calendar,s);call require(s==CROP_CAL_OK,'existing original calendar owner')
  call construct_prescribed_fixed_calendar(calendar,[first%parameters,second%parameters],plan,s)
  call require(s==0.and.plan%ready(),'typed prescribed plan')
  cold=plan
  open(newunit=u,file=trim(grid),access='stream',form='unformatted',status='old')
  read(u)count;allocate(z(count),dz(count));read(u)z,dz;close(u)
  open(newunit=u,file=trim(history),access='stream',form='unformatted',status='old')
  do i=1,3
    read(u)rows;age=int(rows(1));n=int(rows(2));allocate(root(n+1));read(u)expected,root
    call plan%evaluate_day(starts(1)+age,z-.5d0*dz,view,s)
    ! Day232 is after the prescribed end (inclusive day231), so this source
    ! recurrence oracle is compared through the existing physical view below.
    if(age<232)then
      call require(s==0.and.view%crop_active.and.view%completed_crop_days==age,'source recurrence date')
      call compare(view,expected,root)
      call cold%evaluate_day(starts(1)+age+.75d0,z-.5d0*dz,other,s)
      call require(s==0,'cold same physical day')
      call require(view%forcing%development_stage==other%forcing%development_stage.and. &
        all(view%forcing%cumulative_root_fraction==other%forcing%cumulative_root_fraction),'warm/cold forcing exact')
    else
      call require(s==0.and..not.view%crop_active.and.view%forcing%canopy_capacity_cm==0d0,'crop absent after harvest')
      call require(view%forcing%rooted_nodes==0.and..not.allocated(view%forcing%cumulative_root_fraction),'no root after harvest')
    endif
    deallocate(root)
  enddo
  close(u)
  call plan%evaluate_day(ends(1)+.999d0,z-.5d0*dz,view,s)
  call require(s==0.and.view%crop_index==1.and.view%last_day,'original last crop day inclusive')
  call plan%evaluate_day(ends(1)+1d0,z-.5d0*dz,view,s)
  call require(s==0.and..not.view%crop_active,'next original day is bare')
  call plan%evaluate_day(starts(2),z-.5d0*dz,view,s)
  call require(s==0.and.view%crop_index==2.and.view%first_day.and.view%completed_crop_days==0,'second crop starts independently')
  call require(view%forcing%development_stage==0d0,'second crop development reset')
  call plan%evaluate_day(starts(2)+1d0,z-.5d0*dz,view,s)
  call require(s==0,'second crop day1');call near(view%forcing%development_stage,2d0/116d0,'second original LCC retained')
  call plan%evaluate_day(starts(1),z-.5d0*dz,other,s)
  call require(s==0.and.other%forcing%development_stage==0d0,'read-only plan has no stale cursor')
  nan=ieee_value(0d0,ieee_quiet_nan)
  call plan%evaluate_day(nan,z-.5d0*dz,other,s);call require(s/=0.and..not.other%valid,'nonfinite date refuses')
  call initialize_crop_calendar(starts+.25d0,ends,calendar,s);call require(s==0,'general calendar allows real dates')
  call construct_prescribed_fixed_calendar(calendar,[first%parameters,second%parameters],bad,s)
  call require(s/=0.and..not.bad%ready(),'prescribed daily profile refuses fractional crop start')
  open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new')
  write(u)days,view%forcing%development_stage,view%forcing%leaf_area_index,view%forcing%canopy_capacity_cm, &
    view%forcing%cumulative_root_fraction
  close(u)
  write(*,*)'ORIGINAL_PRESCRIBED_CALENDAR_PASS ',days
contains
  subroutine compare(v,e,r)
    type(prescribed_fixed_day_view_t),intent(in)::v
    real(real64),intent(in)::e(:),r(:)
    integer::k
    call near(v%forcing%development_stage,e(1),'original component DVS')
    call near(v%forcing%leaf_area_index,e(2),'original component LAI')
    call near(v%forcing%canopy%crop_factor,e(3),'original component CF')
    call near(v%forcing%canopy_capacity_cm,e(4),'original component capacity')
    call near(v%forcing%root_depth_cm,e(5),'original component RD')
    call require(size(v%forcing%cumulative_root_fraction)==size(r),'original root shape')
    do k=1,size(r)
      call near(v%forcing%cumulative_root_fraction(k),r(k),'original root CDF')
    enddo
  end subroutine
  subroutine near(a,b,message)
    real(real64),intent(in)::a,b
    character(*),intent(in)::message
    call require(abs(a-b)<=8d0*epsilon(1d0)*max(1d-6,abs(b)),message)
  end subroutine
  subroutine require(ok,message)
    logical,intent(in)::ok
    character(*),intent(in)::message
    if(.not.ok)then
      write(*,*)'ORIGINAL_PRESCRIBED_CALENDAR_FAIL ',message
      error stop 1
    endif
  end subroutine
end program
