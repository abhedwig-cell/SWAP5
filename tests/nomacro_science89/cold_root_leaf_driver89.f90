program cold_root_leaf_driver89
 use iso_fortran_env,only:int64,real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan,ieee_positive_inf
 use mod_dry_canopy_energy19
 use mod_cold_root_warm_leaf89
 implicit none
 integer(int64),parameter::INPUT_MAGIC=int(z'533543524c303839',int64),REQUEST_MAGIC=int(z'5335435251303839',int64),RESULT_MAGIC=int(z'5335435253303839',int64)
 integer(int64)::input(76)
 integer(int64),allocatable::before(:),after(:),reference(:),observed(:)
 type(cold_root_leaf89_request_t)::r,good,bad,warm
 type(cold_root_leaf89_result_t)::result,direct,refused,retry,warmed
 type(dry_canopy19_result_t)::legacy,old_warm
 real(real64)::values(10)
 integer::i,j,at,unit,bytes,new_calls=0,old_calls=0,refusals=0,retries=0
 character(1024)::path
 character(64)::stem
 call get_command_argument(1,path);inquire(file=trim(path),size=bytes)
 if(bytes/=76*8)error stop 'input89 size'
 open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old');read(unit)input;close(unit)
 if(any(input(:4)/=[INPUT_MAGIC,1_int64,2_int64,6_int64]))error stop 'input89 header'
 write(*,'(a)')'SCIENCE89_ACTUAL_RETAINED_COLD_LIQUID_ROOT_TO_WARM_DRY_LEAF_V1'
 do i=1,6
  at=5+(i-1)*12;values=transfer(input(at+2:at+11),values)
  if(input(at)/=merge(1_int64,2_int64,i<=3).or.input(at+1)/=int(mod(i-1,3)+1,int64))error stop 'input89 case identity'
  call initialize_request(values,r);before=request_words(r)
  call new_leaf(r,result);call old_leaf(r%leaf,legacy)
  if(.not.result%produced.or.result%status/=CL89_OK.or..not.result%complete_for_declared_cold_root_warm_leaf)error stop 'cold leaf89 refused'
  if(result%whole_crop_energy_complete.or.result%full_swap_energy_complete.or.result%leaf%whole_crop_energy_complete.or.result%leaf%full_swap_energy_complete)error stop 'scope89 promotion'
  if(any(r%leaf%donor_temperature<0))then
   if(legacy%produced.or.legacy%status/=E19_DOMAIN.or.result%legacy_warm_entry_reused)error stop 'old warm domain not preserved'
  else
   if(.not.legacy%produced.or..not.result%legacy_warm_entry_reused)error stop 'old warm delegation missing'
   if(any(old_words(result%leaf)/=old_words(legacy)))error stop 'old warm result changed'
  endif
  after=request_words(r);if(any(before/=after))error stop 'root donor request mutated'
  write(stem,'(a,i0)')'case',i
  call save(trim(stem)//'-before.bin',before);call save(trim(stem)//'-after.bin',after)
  call save(trim(stem)//'-result.bin',result_words(result));call save(trim(stem)//'-legacy.bin',old_words(legacy))
  if(i==1)then
   good=r;direct=result;reference=result_words(result)
   if(.not.any(good%leaf%donor_temperature<0))error stop 'cold baseline absent'
  endif
 enddo
 do j=1,33
  bad=good
  select case(j)
  case(1);bad%donor_liquid_known(1)=.false.
  case(2);deallocate(bad%donor_liquid_known)
  case(3);bad%donor_liquid_known=[.true.]
  case(4);bad%leaf%donors_available=.false.
  case(5);bad%leaf%forcing_available=.false.
  case(6);bad%leaf%caloric_range_available=.false.
  case(7);bad%leaf%actual_water_owned=.false.
  case(8);bad%instantaneous_liquid_root_transport_declared=.false.
  case(9);bad%leaf%other_heat_or_storage_active=.true.
  case(10);bad%leaf%dry_massless_warm_leaf_declared=.false.
  case(11);bad%leaf%donor_temperature(1)=ieee_value(0d0,ieee_quiet_nan)
  case(12);bad%leaf%radiation=ieee_value(0d0,ieee_quiet_nan)
  case(13);bad%leaf%donor_temperature=[-.02d0]
  case(14);bad%leaf%root_withdrawal=[1d-6]
  case(15);bad%leaf%soil_withdrawal=[1d-6]
  case(16);bad%leaf%root_withdrawal(1)=-1d-6
  case(17);bad%leaf%root_withdrawal(1)=2*good%leaf%soil_withdrawal(1)
  case(18);bad%leaf%transpiration=2*good%leaf%transpiration
  case(19);bad%leaf%air_contact=-.01d0
  case(20);bad%leaf%transpiration=-1d-6
  case(21);bad%leaf%donor_temperature(1)=-21d0
  case(22);bad%leaf%donor_temperature(1)=21d0
  case(23);bad%leaf%temperature_range=[-1d0,50d0]
  case(24);bad%donor_temperature_range_C=[-21d0,20d0]
  case(25);bad%leaf%root_withdrawal=0;bad%leaf%transpiration=0;bad%leaf%air_contact=0
  case(26);bad%leaf%radiation=-1d0
  case(27);bad%leaf%radiation=10d0
  case(28);bad%leaf%temperature_range(2)=ieee_value(0d0,ieee_positive_inf)
  case(29);bad%leaf%soil_withdrawal(1)=-1d-6
  case(30);deallocate(bad%leaf%donor_temperature)
  case(31);deallocate(bad%leaf%root_withdrawal)
  case(32);deallocate(bad%leaf%soil_withdrawal)
  case(33);bad%leaf%radiation=huge(1d0);bad%leaf%air_contact=0
  end select
  before=request_words(bad);call new_leaf(bad,refused);after=request_words(bad)
  if(size(before)/=size(after))error stop 'refusal89 changed allocation'
  if(any(before/=after))error stop 'refusal89 changed request bytes'
  if(refused%produced.or.refused%status==CL89_OK.or.refused%complete_for_declared_cold_root_warm_leaf)error stop 'invalid cold leaf89 accepted'
  if(refused%leaf%produced.or.refused%leaf%complete_for_declared_leaf.or.refused%legacy_warm_entry_reused)error stop 'partial leaf89 published'
  if(any([refused%leaf%leaf_temperature,refused%leaf%root_energy,refused%leaf%air_energy,refused%leaf%vapor_energy, &
   refused%leaf%mass_residual,refused%leaf%energy_residual]/=0))error stop 'partial numerical89 value'
  refusals=refusals+1;call new_leaf(good,retry);observed=result_words(retry)
  if(size(observed)/=size(reference).or.any(observed/=reference))error stop 'direct leaf89 retry changed'
  retries=retries+1;write(stem,'(a,i0)')'negative',j
  call save(trim(stem)//'-before.bin',before);call save(trim(stem)//'-after.bin',after)
  call save(trim(stem)//'-result.bin',result_words(refused));call save(trim(stem)//'-retry.bin',observed)
 enddo
 warm=good;warm%leaf%donor_temperature=[10d0,15d0];before=request_words(warm)
 call new_leaf(warm,warmed);call old_leaf(warm%leaf,old_warm);after=request_words(warm)
 if(any(before/=after))error stop 'warm preservation89 input changed'
 if(.not.warmed%produced.or..not.warmed%legacy_warm_entry_reused.or..not.old_warm%produced)error stop 'warm delegation89 failed'
 if(any(old_words(warmed%leaf)/=old_words(old_warm)))error stop 'warm delegate89 full result differs'
 call save('warm-before.bin',before);call save('warm-after.bin',after)
 call save('warm-result.bin',result_words(warmed));call save('warm-legacy.bin',old_words(old_warm))
 if(new_calls/=73.or.old_calls/=7.or.refusals/=33.or.retries/=33)error stop 'actual leaf89 call count'
 write(*,'(a,6(1x,i0))')'ACTUAL89_COUNTS',new_calls,old_calls,refusals,retries,6,1
 write(*,'(a)')'BOUNDED89_COLD_LIQUID_ROOT_WARM_DRY_LEAF_ONLY_NO_SOIL_OR_HEAT_REPLAY'
contains
 subroutine initialize_request(v,q)
  real(real64),intent(in)::v(10)
  type(cold_root_leaf89_request_t),intent(out)::q
  q=cold_root_leaf89_request_t()
  q%leaf%root_withdrawal=v(3:4);q%leaf%soil_withdrawal=v(3:4);q%leaf%donor_temperature=v(5:6)
  q%leaf%transpiration=v(7);q%leaf%radiation=v(8);q%leaf%air_contact=v(9);q%leaf%air_temperature=v(10)
  q%leaf%temperature_range=[0d0,50d0];q%donor_temperature_range_C=[-20d0,20d0];q%donor_liquid_known=[.true.,.true.]
  q%instantaneous_liquid_root_transport_declared=.true.;q%leaf%forcing_available=.true.;q%leaf%actual_water_owned=.true.
  q%leaf%donors_available=.true.;q%leaf%caloric_range_available=.true.;q%leaf%dry_massless_warm_leaf_declared=.true.
 end subroutine
 subroutine new_leaf(q,v)
  type(cold_root_leaf89_request_t),intent(in)::q
  type(cold_root_leaf89_result_t),intent(out)::v
  new_calls=new_calls+1;write(*,'(a,1x,i0)')'ACTUAL_NEW_LEAF_CALL',new_calls
  call trial_cold_root_leaf89(q,v)
 end subroutine
 subroutine old_leaf(q,v)
  type(dry_canopy19_request_t),intent(in)::q
  type(dry_canopy19_result_t),intent(out)::v
  old_calls=old_calls+1;write(*,'(a,1x,i0)')'ACTUAL_OLD_WARM_LEAF_CALL',old_calls
  call trial_dry_canopy19(q,v)
 end subroutine
 function request_words(q)result(w)
  type(cold_root_leaf89_request_t),intent(in)::q
  integer(int64),allocatable::w(:)
  integer(int64)::sizes(4)
  sizes=-1
  if(allocated(q%leaf%root_withdrawal))sizes(1)=size(q%leaf%root_withdrawal)
  if(allocated(q%leaf%soil_withdrawal))sizes(2)=size(q%leaf%soil_withdrawal)
  if(allocated(q%leaf%donor_temperature))sizes(3)=size(q%leaf%donor_temperature)
  if(allocated(q%donor_liquid_known))sizes(4)=size(q%donor_liquid_known)
  w=[REQUEST_MAGIC,1_int64,2_int64,0_int64, &
   int(merge(1,0,q%leaf%forcing_available),int64),int(merge(1,0,q%leaf%actual_water_owned),int64), &
   int(merge(1,0,q%leaf%donors_available),int64),int(merge(1,0,q%leaf%caloric_range_available),int64), &
   int(merge(1,0,q%leaf%dry_massless_warm_leaf_declared),int64),int(merge(1,0,q%leaf%other_heat_or_storage_active),int64), &
   int(merge(1,0,q%instantaneous_liquid_root_transport_declared),int64),sizes, &
   transfer([q%leaf%radiation,q%leaf%air_contact,q%leaf%air_temperature,q%leaf%transpiration,q%leaf%temperature_range,q%donor_temperature_range_C],[0_int64])]
  if(allocated(q%leaf%root_withdrawal))w=[w,transfer(q%leaf%root_withdrawal,[0_int64])]
  if(allocated(q%leaf%soil_withdrawal))w=[w,transfer(q%leaf%soil_withdrawal,[0_int64])]
  if(allocated(q%leaf%donor_temperature))w=[w,transfer(q%leaf%donor_temperature,[0_int64])]
  if(allocated(q%donor_liquid_known))w=[w,int(merge(1,0,q%donor_liquid_known),int64)]
  w(4)=size(w)-4
 end function
 function old_words(v)result(w)
  type(dry_canopy19_result_t),intent(in)::v
  integer(int64),allocatable::w(:)
  w=[int(v%status,int64),int(merge(1,0,v%produced),int64),int(merge(1,0,v%complete_for_declared_leaf),int64), &
   int(merge(1,0,v%whole_crop_energy_complete),int64),int(merge(1,0,v%full_swap_energy_complete),int64), &
   transfer([v%leaf_temperature,v%root_energy,v%air_energy,v%vapor_energy,v%mass_residual,v%energy_residual],[0_int64])]
 end function
 function result_words(v)result(w)
  type(cold_root_leaf89_result_t),intent(in)::v
  integer(int64),allocatable::w(:)
  w=[RESULT_MAGIC,1_int64,2_int64,18_int64,int(v%status,int64),int(v%parent_status,int64), &
   int(merge(1,0,v%produced),int64),int(merge(1,0,v%complete_for_declared_cold_root_warm_leaf),int64), &
   int(merge(1,0,v%legacy_warm_entry_reused),int64),int(merge(1,0,v%whole_crop_energy_complete),int64), &
   int(merge(1,0,v%full_swap_energy_complete),int64),old_words(v%leaf)]
 end function
 subroutine save(name,w)
  character(*),intent(in)::name
  integer(int64),intent(in)::w(:)
  integer::u
  open(newunit=u,file=name,access='stream',form='unformatted',status='new');write(u)w;close(u)
 end subroutine
end program
