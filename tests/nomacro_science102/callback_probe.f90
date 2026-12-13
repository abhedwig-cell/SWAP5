! Qualification instrumentation over the literal public E14 module and real E08.
module mod_science102_probe
 use iso_fortran_env,only:int64,real64
 use mod_soil_energy08
 use mod_soil_energy08_packet,only:write_energy08_request,write_energy08_result
 implicit none
 integer,save::phase=0,accepted=0,water_refusals=0,heat_refusals=0
 integer(int64),allocatable,save::reference_words(:)
 interface
  subroutine real_trial102(r,result,top_node_temperature_c,top_surface_feedback)
   import soil_energy08_request_t,soil_energy08_result_t,real64
   type(soil_energy08_request_t),intent(in)::r
   type(soil_energy08_result_t),intent(out)::result
   real(real64),intent(in),optional::top_node_temperature_c,top_surface_feedback
  end subroutine
 end interface
 contains
 function physical_image102() result(image)
  use mod_soiltemperature,only:tsoil,heacap,heacon,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  use mod_grid,only:numnod
  use variables,only:h,theta,thetm1,q,qrot,qimmob,pond,qtop,qbot,t1900,dt
  use mod_irrigation,only:qssdi
  integer(int64),allocatable::image(:)
  real(real64),allocatable::values(:)
  values=[tsoil,heacap,heacon,h(1:numnod),theta(1:numnod),thetm1(1:numnod), &
   q(1:numnod+1),qrot(1:numnod),qimmob(1:numnod),qssdi(1:numnod),tetop,tebot,pond,qtop,qbot,t1900,dt]
  image=[transfer(values,[0_int64],size(values)),int(ipos_qtop,int64),int(ipos_tetop,int64), &
   int(ipos_tebot,int64),int(accepted,int64)]
 end function
 function result_words102(v) result(words)
  type(soil_energy08_result_t),intent(in)::v
  integer(int64),allocatable::words(:)
  real(real64),allocatable::values(:)
  if(v%status/=E08_OK.or..not.v%produced)error stop 'Probe102 expected real valid candidate'
  values=[v%top_reaction_energy,v%storage_change,v%external_energy,v%residual,v%temperature, &
   v%conductive_energy,v%water_energy,v%gas_energy,v%cell_storage_change,v%cell_external_energy,v%cell_residual]
  words=[int(v%status,int64),int(merge(1,0,v%produced),int64),int(merge(1,0,v%complete_for_soil_contract),int64), &
   int(merge(1,0,v%full_swap_energy_complete),int64),int(merge(1,0,v%top_temperature_constrained),int64), &
   transfer(values,[0_int64],size(values))]
 end function
 subroutine save_words102(path,words)
  character(len=*),intent(in)::path
  integer(int64),intent(in)::words(:)
  integer::u
  open(newunit=u,file=path,access='stream',form='unformatted',status='new',action='write');write(u)words;close(u)
 end subroutine
 subroutine trace102(path,r,result)
  use variables,only:t1900,dt
  character(len=*),intent(in)::path
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  integer::u
  open(newunit=u,file=path,status='new',action='write')
  write(u,'(a,2(1x,es26.17e3))')'ENERGY08_STEP',t1900,dt
  call write_energy08_request(u,r);call write_energy08_result(u,result);close(u)
 end subroutine
 subroutine intercept102(r,result,top_node_temperature_c,top_surface_feedback)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in),optional::top_node_temperature_c,top_surface_feedback
  type(soil_energy08_request_t)::bad
  type(soil_energy08_result_t)::reference
  if(present(top_node_temperature_c).or.present(top_surface_feedback))error stop 'Probe102 selects prescribed heat only'
  select case(phase)
  case(1)
   call real_trial102(r,reference)
   reference_words=result_words102(reference)
   call save_words102('PUBLIC102_VALID_UNPUBLISHED.bin',reference_words)
   call trace102('PUBLIC102_VALID_UNPUBLISHED.txt',r,reference)
   bad=r;bad%water_face(size(r%dz)/2)=bad%water_face(size(r%dz)/2)+1d-4
   call real_trial102(bad,result)
   if(result%status/=E08_WATER.or.result%produced.or.result%complete_for_soil_contract.or.result%full_swap_energy_complete) &
    error stop 'Probe102 genuine water refusal lost'
   water_refusals=water_refusals+1;call trace102('PUBLIC102_BAD_WATER.txt',bad,result)
  case(2)
   bad=r;bad%heat_available(1)=.false.
   call real_trial102(bad,result)
   if(result%status/=E08_HEAT.or.result%produced.or.result%complete_for_soil_contract.or.result%full_swap_energy_complete) &
    error stop 'Probe102 genuine missing heat refusal lost'
   heat_refusals=heat_refusals+1;call trace102('PUBLIC102_BAD_HEAT.txt',bad,result)
  case default
   call real_trial102(r,result,top_node_temperature_c,top_surface_feedback)
   if(phase==3)then
    call save_words102('PUBLIC102_DIRECT_RETRY.bin',result_words102(result))
    call trace102('PUBLIC102_DIRECT_RETRY.txt',r,result)
    if(any(result_words102(result)/=reference_words))error stop 'Probe102 dirty-state direct retry differs'
   end if
  end select
 end subroutine
end module

subroutine probe_temperature102(task)bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:int64
 use mod_energy14_original_temperature,only:energy14_try_temperature,E14_OK
 use mod_science102_probe
 implicit none
 integer(c_int),intent(in)::task
 integer(c_int)::status
 integer(int64),allocatable::before(:)
 integer::u
 if(task==2.and.accepted==4)then
  before=physical_image102();call save_words102('PUBLIC102_BEFORE.bin',before)
  phase=1;call energy14_try_temperature(task,status)
  if(status/=E08_WATER.or.any(physical_image102()/=before))error stop 'Public102 water refusal changed declared physical image'
  call save_words102('PUBLIC102_AFTER_WATER.bin',physical_image102())
  ! Do not restore globals or private original scratch after either refusal.
  phase=2;call energy14_try_temperature(task,status)
  if(status/=E08_HEAT.or.any(physical_image102()/=before))error stop 'Public102 heat refusal changed declared physical image'
  call save_words102('PUBLIC102_AFTER_HEAT.bin',physical_image102())
  phase=3;call energy14_try_temperature(task,status)
  if(status/=E14_OK)error stop 'Public102 valid direct retry refused'
  phase=0
 else
  call energy14_try_temperature(task,status)
  if(status/=E14_OK)error stop 'Public102 ordinary callback refused'
 end if
 if(task==2)then
  accepted=accepted+1
  open(newunit=u,file='PUBLIC102_COUNTS.txt',status='replace',action='write')
  write(u,'(a)')'FULL_THERMAL_ARRAYS_OBSERVED_WATER_AND_LOOKUP_IMAGE_ONLY_NOT_ALL_PRIVATE_STATE'
  write(u,'(4i12)')accepted,water_refusals,heat_refusals,size(physical_image102());close(u)
 end if
end subroutine
