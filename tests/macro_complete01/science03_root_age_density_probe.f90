program science03_root_age_density_probe
  use,intrinsic::iso_fortran_env,only:real64,real128
  use mod_macropore_root_age_density
  implicit none
  type(root_age_density_input_t)::q,bad
  type(root_age_density_error_t)::e,be
  type(root_age_density_result_t)::r
  real(real64)::old(13)
  real(real128)::age,tip_derivative
  integer::unit,i,cap
  character(2048)::path,arg
  call get_command_argument(1,path);cap=20000
  call get_command_argument(2,arg);if(len_trim(arg)>0)read(arg,*)cap
  open(newunit=unit,file=trim(path),status='old');read(unit,*)old;read(unit,*)q%front_derivative;read(unit,*)tip_derivative;close(unit)
  q%wall=old(1);q%smax=old(2);q%alpha=old(3);q%theta_deficit=old(4);q%moisture_range=old(5);age=real(old(6),real128)
  q%gap=old(7);q%parallel=old(8);q%shape=old(9);q%nominal=old(10);q%conductivity=old(11);q%diameter=old(12)
  q%head_difference=old(13);q%root_age=sqrt(age)
  do i=1,8
    bad=q;be=e
    select case(i)
    case(2)
      bad%root_age=0;bad%gap=bad%theta_deficit;bad%front_derivative=tip_derivative;bad%head_difference=.2d0
    case(3)
      bad%root_age=1.e-200_real128;bad%gap=bad%theta_deficit;bad%front_derivative=tip_derivative;bad%head_difference=.2d0
    case(4)
      be%wall=1.e-17_real128;be%theta_deficit=1.e-17_real128;be%moisture_range=1.e-17_real128
      be%gap=1.e-15_real128;be%head_difference=1.e-16_real128;be%root_age=1.e-16_real128
      be%front_derivative=1.e-16_real128
    case(5)
      bad%root_age=-1
    case(6)
      bad%front_derivative=-1
    case(7)
      bad%theta_deficit=0;bad%gap=0;bad%root_age=0;bad%front_derivative=tip_derivative;bad%head_difference=.2d0
    case(8)
      be%root_age=-1
    end select
    write(*,'(a,i8,2es46.36e4)')'ROOT_PARAMETERS ',i,bad%root_age,bad%front_derivative
    call evaluate_root_age_density(bad,be,r,cap)
    write(*,'(a,4i8,l3,3es27.17e4,3es46.36e4)')'ROOT_DENSITY ',i,r%status,r%work_used,r%winner,r%available, &
      r%phi,r%darcy,r%rate,r%phi_error,r%darcy_error,r%rate_error
    if(cap==0.or.i==5.or.i==6.or.i==8)then
      call require(.not.r%available.and.r%rate==0.and.r%phi_error==0,'no partial weighted result')
    else
      call require(r%available,'finite weighted arithmetic')
      if(i==2.or.i==3)call require(r%darcy==0.or.i==3,'exact newborn Darcy limit')
    endif
  enddo
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'ROOT_DENSITY_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
