! Opt-in full-period original caller, explicit 512-callback cost cap. Literal original kernel supplies conductivity
! and an UNPUBLISHED legacy candidate; unchanged E08 owns corrected publication.
subroutine wrapped_temperature101(task) bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:int64,real64,real128
 use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,fquartz,fclay,forg,swtopbhea,swbotbhea, &
  ipos_qtop,ipos_tetop,ipos_tebot,ntgtoptab,tgtoptab
 use mod_grid,only:numnod,dz,disnod,layer
 use variables,only:theta,thetm1,thetas,t1900,dt,h,q,pond,qtop,qbot,qrot,qimmob,swbotb
 use mod_irrigation,only:qssdi
 use mod_swap_base,only:swcalt,swtill,swmacro,swdra
 use mod_linear_mixture_sensible_storage
 use mod_soil_energy08
 implicit none
 integer(c_int),intent(in)::task
 type(soil_energy08_request_t)::request
 type(soil_energy08_result_t)::candidate,rejected,retry
 real(real64)::old_t(numnod),old_cap(numnod),old_cond(numnod),old_top,old_bottom
 real(real64)::work_cap(numnod),work_cond(numnod),legacy_t(numnod),legacy_top,work_bottom
 real(real64)::solid(numnod),water(numnod+1),gas(numnod+1),raw_qtop,heat_rate
 integer::local_qtop_pos
 integer::old_pos(3),work_pos(3),j,status,u
 integer(int64),save::steps=0,trial_calls=0,positive_calls=0,water_refusals=0,heat_refusals=0
 integer(int64),allocatable::before(:),after_bad(:),after_retry(:),first_result(:),retry_result(:)
 character(len=256)::name
 interface
  subroutine original_temperature101(t) bind(C,name='__real___mod_soiltemperature_MOD_soiltemperature')
   import c_int
   integer(c_int),intent(in)::t
  end subroutine
 end interface
 if(task/=2)then
  call original_temperature101(task)
  return
 end if
 if(swtill/=0.or.swmacro/=0.or.swbotb/=6.or.swdra/=0.or.swcalt/=2)error stop 10101
 if(swtopbhea/=3.or.swbotbhea/=1.or.numnod/=34.or.dt<=0d0.or.steps>=512)error stop 10102
 if(pond/=0d0.or.qtop/=0d0.or.qbot/=0d0)error stop 10103
 if(any(qrot(1:numnod)/=0d0).or.any(qimmob(1:numnod)/=0d0).or.any(qssdi(1:numnod)/=0d0))error stop 10104
 old_t=tsoil(1:numnod);old_cap=heacap(1:numnod);old_cond=heacon(1:numnod)
 old_top=tetop;old_bottom=tebot;old_pos=[ipos_qtop,ipos_tetop,ipos_tebot]
 before=public_image101()
 local_qtop_pos=ipos_qtop
 call afgen_2(tgtoptab,2*ntgtoptab,t1900,raw_qtop,local_qtop_pos)
 if(abs(raw_qtop)/=1d0)error stop 10105
 heat_rate=raw_qtop*8.64d0
 ! This original candidate is never published as a corrected accepted state.
 call original_temperature101(task)
 legacy_t=tsoil(1:numnod);work_cap=heacap(1:numnod);work_cond=heacon(1:numnod)
 legacy_top=tetop;work_bottom=tebot;work_pos=[ipos_qtop,ipos_tetop,ipos_tebot]
 call frame101('unpublished-legacy-conduction101.bin',10100_int64,legacy_t,legacy_top)
 tsoil(1:numnod)=old_t;heacap(1:numnod)=old_cap;heacon(1:numnod)=old_cond
 tetop=old_top;tebot=old_bottom;ipos_qtop=old_pos(1);ipos_tetop=old_pos(2);ipos_tebot=old_pos(3)
 if(any(public_image101()/=before))error stop 'Original101 declared public beforeimage not restored before trial'
 request=soil_energy08_request_t()
 allocate(request%material(numnod),request%dz(numnod),request%water0(numnod),request%water1(numnod), &
  request%temperature0(numnod),request%conductance(numnod-1),request%water_face(numnod+1), &
  request%gas_face(numnod+1),request%water_in(numnod),request%water_out(numnod), &
  request%gas_in(numnod),request%gas_out(numnod),request%water_source_t(numnod),request%gas_source_t(numnod), &
  request%water_source_available(numnod),request%gas_source_available(numnod))
 do j=1,numnod
  solid(j)=real((real(fquartz(layer(j)),real128)*2660*800+real(fclay(layer(j)),real128)*2650*900+ &
   real(forg(layer(j)),real128)*1300*1920)/1000000,real64)
  call initialize_linear_mixture_sensible_storage_parameters(thetas(j),solid(j),4.18d0,.001212d0,0d0, &
   request%material(j),status)
  if(status/=LMSS_OK)error stop 'Original101 material binding refused'
 end do
 water=0d0;water(2:numnod)=-dt*q(2:numnod);gas=-water;gas(1)=0d0;gas(numnod+1)=0d0
 request%dz=dz(1:numnod);request%water0=thetm1(1:numnod);request%water1=theta(1:numnod)
 request%temperature0=old_t;request%conductance=dt*work_cond(2:numnod)/disnod(2:numnod)
 request%water_face=water;request%gas_face=gas
 request%water_in=0d0;request%water_out=0d0;request%gas_in=0d0;request%gas_out=0d0
 request%water_source_t=0d0;request%gas_source_t=0d0
 request%water_source_available=.false.;request%gas_source_available=.false.
 request%heat_available=.true.;request%heat_into=[dt*heat_rate,0d0];request%contact=0d0
 call trial_soil_energy08(request,candidate);trial_calls=trial_calls+1
 if(candidate%status/=E08_OK.or..not.candidate%produced.or..not.candidate%complete_for_soil_contract.or. &
  candidate%full_swap_energy_complete)error stop 'Valid original101 conservative trial refused'
 positive_calls=positive_calls+1
 if(any(public_image101()/=before))error stop 'Unpublished original101 valid candidate changed public state'
 if(steps==4)then
  call save_words101('late101_BEFORE.bin',before)
  call result101('late101_VALID_CANDIDATE.bin',candidate,0_int64)
  first_result=result_image101(candidate)
  request%water_face(numnod/2)=request%water_face(numnod/2)+1d-4
  request%gas_face(numnod/2)=-request%water_face(numnod/2)
  call request101('late101_BAD_REQUEST.bin',1_int64)
  call trial_soil_energy08(request,rejected);trial_calls=trial_calls+1
  if(rejected%status/=E08_WATER.or.rejected%produced.or.rejected%complete_for_soil_contract.or. &
   rejected%full_swap_energy_complete)error stop 'Original101 real water refusal changed role'
  water_refusals=water_refusals+1;call result101('late101_BAD_RESULT.bin',rejected,1_int64)
  after_bad=public_image101();call save_words101('late101_AFTER_BAD.bin',after_bad)
  if(any(after_bad/=before))error stop 'Original101 refused trial changed declared thermal/water image'
  ! Reset rejected INPUT fields only. Do not restore any global physical state.
  request%water_face=water;request%gas_face=gas
  request%heat_available(1)=.false.
  call request101('late101_HEAT_BAD_REQUEST.bin',2_int64)
  call trial_soil_energy08(request,rejected);trial_calls=trial_calls+1
  if(rejected%status/=E08_HEAT.or.rejected%produced.or.rejected%complete_for_soil_contract.or. &
   rejected%full_swap_energy_complete)error stop 'Original101 genuine missing heat refusal changed role'
  heat_refusals=heat_refusals+1;call result101('late101_HEAT_BAD_RESULT.bin',rejected,2_int64)
  after_bad=public_image101();call save_words101('late101_AFTER_HEAT_BAD.bin',after_bad)
  if(any(after_bad/=before))error stop 'Original101 heat refusal changed public image'
  request%heat_available=.true.
  call trial_soil_energy08(request,retry);trial_calls=trial_calls+1
  if(retry%status/=E08_OK.or..not.retry%produced.or..not.retry%complete_for_soil_contract.or. &
   retry%full_swap_energy_complete)error stop 'Original101 direct valid retry refused'
  positive_calls=positive_calls+1;retry_result=result_image101(retry)
  call result101('late101_RETRY_CANDIDATE.bin',retry,0_int64)
  after_retry=public_image101();call save_words101('late101_AFTER_RETRY.bin',after_retry)
  if(any(after_retry/=before).or.any(retry_result/=first_result))error stop 'Original101 direct retry differs without state restore'
  candidate=retry
 end if
 write(name,'("e08-request101-",i3.3,".bin")')steps
 call request101(trim(name),0_int64)
 write(name,'("e08-result101-",i3.3,".bin")')steps
 call result101(trim(name),candidate,0_int64)
 ! Single publication, only after complete valid conservative trial and retry.
 tsoil(1:numnod)=candidate%temperature;heacap(1:numnod)=work_cap;heacon(1:numnod)=work_cond
 tetop=tsoil(1)+heat_rate*.5d0*dz(1)/work_cond(1);tebot=work_bottom;ipos_qtop=work_pos(1);ipos_tetop=work_pos(2);ipos_tebot=work_pos(3)
 call frame101('accepted-conservative-water-heat101.bin',10101_int64,tsoil(1:numnod),tetop)
 steps=steps+1
 open(newunit=u,file='COUNTS101.txt',status='replace',action='write')
 write(u,'(a)')'FULL_PERIOD_COUNTS_NOT_A_COMPLETION_CLAIM'
 write(u,'(5i12)')steps,trial_calls,positive_calls,water_refusals,heat_refusals
 close(u)

contains
 function public_image101() result(image)
  integer(int64),allocatable::image(:)
  real(real64),allocatable::values(:)
  values=[tsoil(1:numnod),heacap(1:numnod),heacon(1:numnod),h(1:numnod),theta(1:numnod), &
   thetm1(1:numnod),q(1:numnod+1),qrot(1:numnod),qimmob(1:numnod),qssdi(1:numnod), &
   tetop,tebot,pond,qtop,qbot,t1900,dt]
  image=[transfer(values,[0_int64],size(values)),int(ipos_qtop,int64),int(ipos_tetop,int64),int(ipos_tebot,int64),steps]
 end function
 function result_image101(value) result(image)
  type(soil_energy08_result_t),intent(in)::value
  integer(int64),allocatable::image(:)
  real(real64),allocatable::values(:)
  values=[value%storage_change,value%external_energy,value%residual,value%temperature,value%cell_storage_change, &
   value%cell_external_energy,value%cell_residual,value%water_energy,value%gas_energy,value%conductive_energy]
  image=[int(value%status,int64),int(merge(1,0,value%produced),int64), &
   int(merge(1,0,value%complete_for_soil_contract),int64),int(merge(1,0,value%full_swap_energy_complete),int64), &
   transfer(values,[0_int64],size(values))]
 end function
 subroutine save_words101(path,image)
  character(len=*),intent(in)::path
  integer(int64),intent(in)::image(:)
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new',action='write')
  write(unit)image
  close(unit)
 end subroutine
 subroutine frame101(path,magic,temperatures,top)
  character(len=*),intent(in)::path
  integer(int64),intent(in)::magic
  real(real64),intent(in)::temperatures(:),top
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='unknown',position='append',action='write')
  write(unit)magic,int(numnod,int64),steps+1,int(swtill,int64),int(swmacro,int64),int(swbotb,int64), &
   int(swdra,int64),int(swtopbhea,int64),int(swbotbhea,int64),t1900,dt,pond,qtop,qbot,top,work_bottom, &
   dz(1:numnod),disnod(1:numnod+1),thetas(1:numnod),thetm1(1:numnod),theta(1:numnod), &
   old_t,temperatures,work_cap,work_cond,fquartz(layer(1:numnod)),fclay(layer(1:numnod)), &
   forg(layer(1:numnod)),q(1:numnod+1),qrot(1:numnod),qimmob(1:numnod),qssdi(1:numnod),h(1:numnod)
  close(unit)
 end subroutine
 subroutine request101(path,kind)
  character(len=*),intent(in)::path
  integer(int64),intent(in)::kind
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new',action='write')
  write(unit)10101_int64,int(numnod,int64),steps,kind,request%dz,thetas(1:numnod),solid,request%water0, &
   request%water1,request%temperature0,request%conductance,request%water_face,request%gas_face, &
   request%heat_into,raw_qtop,int(merge(1,0,request%heat_available),int64)
  close(unit)
 end subroutine
 subroutine result101(path,value,kind)
  character(len=*),intent(in)::path
  type(soil_energy08_result_t),intent(in)::value
  integer(int64),intent(in)::kind
  integer::unit
  open(newunit=unit,file=path,access='stream',form='unformatted',status='new',action='write')
  write(unit)9602_int64,int(numnod,int64),steps,kind,int(value%status,int64), &
   int(merge(1,0,value%produced),int64),int(merge(1,0,value%complete_for_soil_contract),int64), &
   int(merge(1,0,value%full_swap_energy_complete),int64)
  if(value%status==E08_OK)write(unit)value%storage_change,value%external_energy,value%residual,value%temperature, &
   value%cell_storage_change,value%cell_external_energy,value%cell_residual,value%water_energy, &
   value%gas_energy,value%conductive_energy
  close(unit)
 end subroutine
end subroutine
