! Read-only observation of the original running worker, outside the kernel.
module season_witness11
 use iso_fortran_env,only:int8
 implicit none
 integer,save::observation_unit=0
contains
 subroutine keep_file(source,target)
 character(*),intent(in)::source,target
 integer::u,v,n
 integer(int8),allocatable::bytes(:),check(:)
 open(newunit=u,file=source,status='old',access='stream',form='unformatted')
 inquire(unit=u,size=n);allocate(bytes(n),check(n));read(u)bytes
 open(newunit=v,file=target,status='new',access='stream',form='unformatted')
 write(v)bytes;rewind(v);read(v)check
 if(any(bytes/=check))error stop 'Diagnostic native snapshot readback differs'
 close(v)
 ! The production host also retires a verified owned stage before another
 ! checkpoint. Preserve every byte first; never overwrite a previous witness.
 close(u,status='delete')
 end subroutine
 subroutine observe_season(window)
 use MOD_grid,only:numnod,z
 use variables,only:daynr
 use plant_interface,only:icrop,fl_cropemergence,fl_cropharvest,lai,rd,dvs
 use MOD_wofost,only:s_act
 use MOD_SoilTemperature,only:tsoil
 integer,intent(in)::window
 character(40)::name
 if(window<=0)return
 if(observation_unit==0)then
  open(newunit=observation_unit,file='season-observations.bin',status='new',access='stream',form='unformatted')
  write(observation_unit)numnod,z(:numnod)
 end if
 ! Typed fields, with no record padding or descriptor bytes. Preserve every
 ! daily scalar and every soil temperature without duplicate decimal stdout.
 write(observation_unit)window,daynr,icrop,s_act%ilv,merge(1,0,fl_cropemergence),merge(1,0,fl_cropharvest), &
  lai,rd,dvs,s_act%wlv,s_act%wrt,s_act%wst,s_act%wso,tsoil(:numnod)
 if(any(window==[366,731,1096,1461,1827]))then
  call inoutend(2)
  write(name,'(a,i0,a)')'witness-day-',window,'.end'
  call keep_file('result.end',trim(name))
  write(name,'(a,i0,a)')'witness-day-',window,'.bin'
  call keep_file('macro.bin',trim(name))
  write(*,*)'PVT11_ANNUAL_NATIVE',window
  flush(6)
 end if
 if(window==1827)close(observation_unit)
 end subroutine
end module
