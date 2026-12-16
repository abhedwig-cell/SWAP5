! Read-only observation of the original running worker, outside the kernel.
module season_witness11
 use iso_fortran_env,only:int8
 implicit none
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
 write(*,'(a,4(1x,i0),2(1x,l1),7(1x,es26.17e3))') &
  'PVT11_CROP',window,daynr,icrop,s_act%ilv,fl_cropemergence,fl_cropharvest, &
  lai,rd,dvs,s_act%wlv,s_act%wrt,s_act%wst,s_act%wso
 if(window==1)write(*,'(a,*(1x,es26.17e3))')'PVT11_GRID',z(:numnod)
 write(*,'(a,1x,i0,*(1x,es26.17e3))')'PVT11_HEAT',window,tsoil(:numnod)
 if(any(window==[366,731,1096,1461,1827]))then
  call inoutend(2)
  write(name,'(a,i0,a)')'witness-day-',window,'.end'
  call keep_file('result.end',trim(name))
  write(name,'(a,i0,a)')'witness-day-',window,'.bin'
  call keep_file('macro.bin',trim(name))
 end if
 end subroutine
end module
