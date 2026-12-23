program surface_energy_driver81
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_surface_port_energy71
 use mod_surface_water_observation71
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 implicit none
 type(pure_water31_properties_t)::p
 type(open_water33_state_t)::prior,empty
 type(open_water33_forcing_t)::zero
 type(open_water33_result_t)::seed
 type(surface_water71_t)::w,bad
 type(atmosphere39_forcing_t)::a,bada
 type(surface_port_energy71_result_t)::o,retry
 integer::i,j,n,case,ios,positives=0,negatives=0,budget
 real(real64)::dt,ps(7),donor,nan
 integer(int64)::before(12),after(12)
 p=pure_water31_properties_t(2100d0,-20d0,20d0,.true.,'EXPLICIT_SYNTHETIC_66_70_THERMAL_MATERIAL')
 zero%available=.true.;zero%owner='CALORIC_QUERY_MATERIAL';zero%retention=0
 call trial_open_water33(p,empty,zero,seed)
 if(.not.seed%candidate_available.or..not.seed%mix_ledger%admissible)error stop 'material'
 nan=ieee_value(0d0,ieee_quiet_nan)
 write(*,'(a)')'SCIENCE81_ACTUAL_FROZEN_WATER_LIQUID_SKIN_SCALAR_ENERGY_V1'
 do
  read(*,*,iostat=ios)n,case,dt,ps
  if(ios<0)exit
  if(ios/=0)error stop 'input'
  w=surface_water71_t();w%ready=.true.;w%nodes=n;w%dt_day=dt
  w%pond0_kg_m2=ps(1);w%pond1_kg_m2=ps(2);w%rain_kg_m2=ps(3);w%infiltration_kg_m2=ps(4)
  w%bare_evaporation_kg_m2=ps(5);w%pond_evaporation_kg_m2=ps(6);w%runoff_kg_m2=ps(7)
  prior=open_water33_state_t();prior%water%liquid=ps(1)
  if(ps(1)>0)then
   prior%temperature_available=.true.;prior%water%temperature=10
  endif
  a=atmosphere39_forcing_t();a%owner='DECLARED_SI_ATMOSPHERE71'
  a%forcing_available=.true.;a%properties_available=.true.;a%duration_seconds=dt*86400d0
  a%emissivity=.95d0;a%albedo=.2d0;a%sigma_j_m2_s_K4=5.670374419d-8
  a%air_temperature_c=10;a%air_contact_j_m2_K=2*a%duration_seconds
  a%longwave_down_j_m2=a%sigma_j_m2_s_K4*(10d0+273.15d0)**4*a%duration_seconds
  donor=10;if(ps(3)==0)donor=nan
  before=transfer([prior%water%liquid,prior%water%ice,prior%water%temperature,dt,ps,donor],before)
  call trial_surface_port_energy81(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,-.02d0, &
   donor,ps(3)>0,128,o)
  call trial_surface_port_energy71(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,-.02d0, &
   donor,ps(3)>0,128,retry)
  if(retry%available.or.retry%status==SP71_OK)error stop 'closed warm soil guard removed'
  write(*,'(a,1x,i0)')'CLOSED_WARM_SOIL_GUARD_REFUSAL',retry%status
  if(o%status/=SP71_OK.or..not.o%available)then
   write(*,*)'UNEXPECTED_REFUSAL',n,case,o%status,o%root_residual,o%energy_residual
   error stop 'physical positive'
  endif
  write(*,'(a,2(1x,i0))')'CASE',n,case
  call bits('INPUT',[prior%water%liquid,prior%water%temperature,ps(2:),donor,dt,-.02d0,2d0])
  call bits('ATMOSPHERE',[a%shortwave_j_m2,a%longwave_down_j_m2,a%duration_seconds,a%albedo,a%emissivity, &
   a%sigma_j_m2_s_K4,a%air_contact_j_m2_K,a%air_temperature_c])
  call bits('OUTPUT',[o%temperature,o%contact_into_soil,o%phase%candidate%water%liquid, &
   o%phase%candidate%water%temperature,o%phase%request%heat])
  write(*,'(a,8(1x,es46.35e4))')'DIAGNOSTICS',o%atmosphere,o%atmosphere_parts,o%heat_rounding, &
   o%energy_residual,o%root_residual
  write(*,'(a,4(1x,i0))')'COST',o%evaluations,o%atmosphere_queries,o%caloric_queries,o%phase_calls
  do j=1,10
   bad=w;bada=a;budget=128
   select case(j)
   case(1);bad%ready=.false.
   case(2);bad%pond1_kg_m2=bad%pond1_kg_m2+1d-6
   case(3);bad%bare_evaporation_kg_m2=1d-6
   case(4);bad%pond_evaporation_kg_m2=nan
   case(5);bada%forcing_available=.false.
   case(6);bada%shortwave_j_m2=nan
   case(7);budget=1
   case(8);budget=0
   case(9);bada%longwave_down_j_m2=1d12
   case(10);bad%nodes=1
   end select
   call trial_surface_port_energy81(p,seed%mix_request,prior,bad,bada,2d0,real(dt,real128)*86400,-.02d0, &
    donor,ps(3)>0,budget,retry)
   if(retry%available.or.retry%status==SP71_OK)error stop 'negative accepted'
   write(*,'(a,2(1x,i0))')'NEGATIVE',j,retry%status
   negatives=negatives+1
  enddo
  call trial_surface_port_energy81(p,seed%mix_request,prior,w,a,2d0,real(dt,real128)*86400,-.02d0, &
   donor,ps(3)>0,128,retry)
  if(retry%status/=SP71_OK.or..not.retry%available)error stop 'retry refused'
  if(transfer(retry%temperature,0_int64)/=transfer(o%temperature,0_int64))error stop 'retry changed'
  if(transfer(retry%phase%request%heat(1),0_int64)/=transfer(o%phase%request%heat(1),0_int64))error stop 'retry heat'
  after=transfer([prior%water%liquid,prior%water%ice,prior%water%temperature,dt,ps,donor],after)
  if(any(before/=after))error stop 'input mutation'
  positives=positives+1
 enddo
 if(positives/=8.or.negatives/=80)error stop 'coverage'
 write(*,'(a,2(1x,i0))')'COMPLETE',positives,negatives
contains
 subroutine bits(label,v)
  character(*),intent(in)::label
  real(real64),intent(in)::v(:)
  integer::k
  write(*,'(a)',advance='no')trim(label)
  do k=1,size(v)
   write(*,'(1x,z16.16)',advance='no')transfer(v(k),0_int64)
  enddo
  write(*,*)
 end subroutine
end program
