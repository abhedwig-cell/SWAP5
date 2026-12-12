program surface_driver71
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_pure_water_phase31
 use mod_open_water_phase33,only:open_water33_state_t
 use mod_open_water_ports71
 implicit none
 type(pure_water31_properties_t)::p,badp
 type(open_water33_state_t)::s,bads
 type(open_water71_forcing_t)::f,badf
 type(open_water71_result_t)::o
 integer::i,positives=0,negatives=0
 real(real64)::nan
 p=pure_water31_properties_t(2106d0,-80d0,50d0,.true.,'EXPLICIT_WARM_SURFACE71_FIXTURE')
 nan=ieee_value(0d0,ieee_quiet_nan)
 call positive('empty',0d0,0d0,0d0,nan,0d0,0d0,0d0,0d0)
 call positive('retained_rain_liquid_vapor',10d0,12d0,2d0,8d0,1000d0,3d0,.01d0,8.99d0)
 call positive('pond_drain',10d0,12d0,0d0,nan,0d0,1d0,0d0,9d0)
 call positive('empty_by_liquid_export',10d0,12d0,0d0,nan,0d0,10d0,0d0,0d0)
 call positive('rain_through',0d0,0d0,1d0,8d0,200d0,1d0,0d0,0d0)
 call positive('pond_vapor_cooling',1d0,20d0,0d0,nan,0d0,0d0,.01d0,.99d0)
 call positive('mix_and_export',1d0,20d0,1d0,10d0,0d0,1d0,0d0,1d0)
 call positive('empty_by_vapor_export',1d0,20d0,0d0,nan,2450000d0,0d0,1d0,0d0)
 call positive('upper_temperature',1d0,50d0,0d0,nan,0d0,.25d0,0d0,.75d0)
 call setup(1d0,20d0,1d0,10d0,0d0,1d0,0d0,1d0)
 do i=1,18
  badp=p;bads=s;badf=f
  select case(i)
  case(1);badf%known=.false.
  case(2);badf%heat_known=.false.
  case(3);badf%liquid1_known=.false.
  case(4);badf%liquid_export=-1
  case(5);badf%vapor_export=-1
  case(6);badf%liquid1=-1
  case(7);badf%liquid1=f%liquid1+1d-6
  case(8);badf%rain_temperature_known=.false.
  case(9);badf%rain_temperature=nan
  case(10);badf%rain_temperature=0
  case(11);bads%water%ice=.01d0
  case(12);bads%temperature_available=.false.
  case(13);badf%heat=-1d6
  case(14);badp%ice_cp=0
  case(15);badf%heat=nan
  case(16);badf%owner=''
  case(17);bads%water%liquid=0;bads%water%temperature=0;bads%temperature_available=.true.
  case(18);badf%rain=-1
  end select
  call trial_open_water71(badp,bads,badf,o)
  if(o%candidate_available.or.o%status==OW71_OK)error stop 'negative accepted'
  write(*,'(a,1x,i0,1x,i0)')'NEGATIVE',i,o%status
  negatives=negatives+1
 enddo
 call setup(0d0,0d0,0d0,nan,1d0,0d0,0d0,0d0)
 call trial_open_water71(p,s,f,o)
 if(o%candidate_available.or.o%status/=OW71_RANGE)error stop 'empty heat accepted'
 write(*,'(a,1x,i0,1x,i0)')'NEGATIVE',19,o%status;negatives=negatives+1
 write(*,'(a,1x,i0,1x,i0)')'COMPLETE',positives,negatives
contains
 subroutine bits(label,v)
  character(*),intent(in)::label
  real(real64),intent(in)::v(:)
  integer::j
  write(*,'(a)',advance='no')trim(label)
  do j=1,size(v)
   write(*,'(1x,z16.16)',advance='no')transfer(v(j),0_int64)
  enddo
  write(*,*)
 end subroutine
 subroutine setup(m0,t0,rain,tr,heat,l,v,m1)
  real(real64),intent(in)::m0,t0,rain,tr,heat,l,v,m1
  s=open_water33_state_t();s%water%liquid=m0;s%water%temperature=t0;s%temperature_available=m0>0
  f=open_water71_forcing_t();f%known=.true.;f%heat_known=.true.;f%liquid1_known=.true.
  f%owner='EXPLICIT_ACTUAL_SURFACE_PORT_FIXTURE';f%rain=rain;f%rain_temperature=tr
  f%rain_temperature_known=rain>0;f%heat=heat;f%liquid_export=l;f%vapor_export=v;f%liquid1=m1
 end subroutine
 subroutine positive(label,m0,t0,rain,tr,heat,l,v,m1)
  character(*),intent(in)::label
  real(real64),intent(in)::m0,t0,rain,tr,heat,l,v,m1
  integer(int64)::before(8),after(8)
  call setup(m0,t0,rain,tr,heat,l,v,m1)
  before=transfer([s%water%liquid,s%water%temperature,f%rain,f%rain_temperature,f%heat, &
    f%liquid_export,f%vapor_export,f%liquid1],before)
  call trial_open_water71(p,s,f,o)
  after=transfer([s%water%liquid,s%water%temperature,f%rain,f%rain_temperature,f%heat, &
    f%liquid_export,f%vapor_export,f%liquid1],after)
  if(any(before/=after))error stop 'input physical state changed'
  write(*,'(a,1x,a)')'CASE',trim(label)
  write(*,'(a,1x,i0,3(1x,l1))')'STATUS',o%status,o%candidate_available, &
    o%candidate%temperature_available,o%export_temperature_available
  call bits('INPUT',[m0,t0,rain,tr,heat,l,v,m1])
  call bits('OUTPUT',[o%candidate%water%liquid,o%candidate%water%ice,o%candidate%water%temperature, &
    o%export_temperature,o%liquid_export,o%vapor_export])
  write(*,'(a,2(1x,es46.35e4))')'RESIDUAL',o%water_residual,o%energy_residual
  if(.not.o%candidate_available.or.o%status/=OW71_OK)error stop 'positive refused'
  positives=positives+1
 end subroutine
end program
