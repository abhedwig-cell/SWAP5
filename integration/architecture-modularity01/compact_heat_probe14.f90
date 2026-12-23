! Real original module observer; no alternate physical temperature formula.
module compact_heat_probe14
 use iso_fortran_env,only:int64,real64
 use iso_c_binding,only:c_int64_t
 use MOD_arrays,only:macp,maho,mabbc
 use MOD_grid,only:numnod,dz,disnod
 use MOD_SoilTemperature,only:SoilTemperature,hps_column_state14_t,hps_capture_column14, &
  hps_restore_column14,hps_column_bytes14,hps_workspace_bytes14,hps_parameter_bytes14, &
  hps_poison_workspace14,heacap,heacon,tetop,swtopbhea,swbotbhea
 use MOD_SoilTemperature,only:hps_mod_soiltemperature_write
 use private_process_state10,only:private_write
 use variables,only:dt
 implicit none
! FULL_REFERENCE_DECLARATION14
 interface
  function compact_current_rss14()bind(C)result(value)
   import c_int64_t
   integer(c_int64_t)::value
  end function
 end interface
 contains
 subroutine require14(ok,why)
 logical,intent(in)::ok
 character(*),intent(in)::why
 if(.not.ok)then
  print *,'COMPACT14_FAILURE',why
  error stop 14
 endif
 end subroutine
 logical function same14(a,b)result(ok)
 type(hps_column_state14_t),intent(in)::a,b
 ok=.false.
 if(a%parameter_set_id/=b%parameter_set_id)return
 if(any(a%physical%tsoil/=b%physical%tsoil))return
 if(any(a%memory%heacap/=b%memory%heacap).or.any(a%memory%heacon/=b%memory%heacon))return
 if(a%memory%ipos_qtop/=b%memory%ipos_qtop.or.a%memory%ipos_tetop/=b%memory%ipos_tetop.or. &
  a%memory%ipos_tebot/=b%memory%ipos_tebot)return
 if(a%diagnostics%tetop/=b%diagnostics%tetop.or.a%diagnostics%tebot/=b%diagnostics%tebot)return
 ok=.true.
 end function
 subroutine compact_observe14(window)
 integer,intent(in)::window
 type(hps_column_state14_t)::origin,inputs(3),expected(3),actual
 type(hps_column_state14_t),allocatable::population(:)
 type(full_thermal_reference14_t)::reference
 logical::ok,context_accepted
 real(real64)::old_dz,residual,top_flux
 integer::i,j,k,pass,order(3),population_count,u,whole_bytes,thermal_bytes
 integer(int64)::before_rss,after_rss,bytes
 character(40)::word
 if(window/=1)return
 call hps_capture_column14(origin,ok);call require14(ok,'capture real original column')
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call private_write(u);inquire(unit=u,size=whole_bytes);close(u)
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call hps_mod_soiltemperature_write(u);inquire(unit=u,size=thermal_bytes);close(u)
 print *,'COMPACT14_ACTUAL_CODEC_BYTES',whole_bytes,thermal_bytes
 print *,'COMPACT14_COMPILER_LAYOUT',storage_size(0)/8,storage_size(0d0)/8,storage_size(.false.)/8,macp,maho,mabbc
 old_dz=dz(1);dz(1)=old_dz*1.125_real64
 call hps_restore_column14(origin,context_accepted)
 dz(1)=old_dz
 print *,'COMPACT14_CONTEXT_MISMATCH_ACCEPTED',context_accepted
 call get_environment_variable('COMPACT_EXPECT_CONTEXT_GAP14',word)
 call require14(context_accepted.eqv.(trim(word)=='1'),'context binding result differs from declared control')
 call hps_restore_column14(origin,ok);call require14(ok,'ordinary correct context restore')
 print *,'COMPACT14_MEASURED_OWNER_BYTES',numnod,int(storage_size(reference),int64)/8_int64, &
  hps_column_bytes14(origin),hps_workspace_bytes14(),hps_parameter_bytes14()
 population_count=0;call get_environment_variable('COMPACT_POPULATION14',word)
 if(len_trim(word)>0)read(word,*)population_count
 call require14(population_count>=0.and.population_count<=100000,'bounded logical module population')
 if(population_count>0)then
  before_rss=compact_current_rss14();allocate(population(population_count));bytes=0_int64
  do i=1,population_count
   population(i)=origin;bytes=bytes+hps_column_bytes14(population(i))
  enddo
  after_rss=compact_current_rss14()
  print *,'COMPACT14_ACTUAL_MODULE_POPULATION',population_count,bytes,before_rss,after_rss
  deallocate(population)
 endif
 do i=1,3
  inputs(i)=origin
  inputs(i)%physical%tsoil=inputs(i)%physical%tsoil+real(i-1,real64)*0.25_real64
  call hps_restore_column14(inputs(i),ok);call require14(ok,'independent original thermal base')
  call hps_poison_workspace14();call SoilTemperature(2)
  call hps_capture_column14(expected(i),ok);call require14(ok,'independent original thermal candidate')
  if(swtopbhea<3.and.swbotbhea==1)then
   top_flux=heacon(1)*(tetop-expected(i)%physical%tsoil(1))/disnod(1)
   residual=sum(heacap(:numnod)*(expected(i)%physical%tsoil-inputs(i)%physical%tsoil)*dz(:numnod))-dt*top_flux
   print *,'COMPACT14_REAL_HEAT_ENERGY_RESIDUAL',i,residual
   call require14(abs(residual)<=1d-9,'unchanged original numerical heat integral')
  endif
 enddo
 do pass=1,3
  select case(pass)
  case(1);order=[3,1,2]
  case(2);order=[2,3,1]
  case(3);order=[1,2,3]
  end select
  do j=1,3
   k=order(j)
   call hps_restore_column14(inputs(k),ok);call require14(ok,'reused-worker module restore')
   call hps_poison_workspace14();call SoilTemperature(2)
   call hps_capture_column14(actual,ok);call require14(ok,'reused-worker module candidate')
   call require14(same14(actual,expected(k)),'original module candidate depends on column order')
  enddo
 enddo
 call hps_restore_column14(origin,ok);call require14(ok,'return exact accepted original module origin')
 call hps_capture_column14(actual,ok);call require14(ok.and.same14(actual,origin),'complete module rollback')
 print *,'COMPACT14_REAL_MODULE_REORDER_DIRTY_WORKSPACE_ROLLBACK_PASS'
 end subroutine
end module
