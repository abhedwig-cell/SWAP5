! Saturated cell DAE + finite macropore reservoir using actual original SATFLOW.
program saturated_dae
  use MOD_arrays
  use MOD_grid
  use variables
  use MOD_macropore
  implicit none
  integer::mode,n,j,k,unit
  real(8)::w,wold,hb,hm,hw,g,kv,kl,a,external,initial,exact,matrix_res,balance,source_error
  real(8)::fi(macp),fit(madm),fo(madm,macp),fot(madm),coldw,coldext,coldt,clock
  real(8)::restored_parameters(5),coldhead,coldmacrohead
  character(32)::tag
  a=.2d0;kv=.1d0;kl=.04d0;g=kv*kl/(kv+kl);initial=.2d0
  z=0d0;dz=2d0;ICpBtDm=1;cdarcy=kl;numnod=1
  do mode=1,2
    hb=merge(.5d0,2d0,mode==1)
    exact=a*hb+(initial-a*hb)*exp(-g/a)
    do k=3,9
      n=2**k;dt=1d0/n;w=initial;external=0d0;balance=0d0;source_error=0d0
      do j=1,n
        wold=w
        w=(wold+g*hb*dt)/(1d0+g*dt/a)
        hw=w/a;hm=(kv*hb+kl*hw)/(kv+kl);h(1)=hm
        fi=0d0;fit=0d0;fo=0d0;fot=0d0
        call SATFLOW(0,2,1,1,1d0,1,1d0,hw,fi,fit,fo,fot)
        call SATFLOW(1,2,1,1,1d0,1,1d0,hw,fi,fit,fo,fot)
        call SATFLOW(2,2,1,1,1d0,1,1d0,hw,fi,fit,fo,fot)
        matrix_res=kv*(hb-hm)*dt+fo(2,1)-fi(1)
        source_error=max(source_error,abs(w-wold-(fi(1)-fo(2,1))))
        external=external+kv*(hb-hm)*dt
        balance=max(balance,abs(w-initial-external),abs(matrix_res))
        ! Own restart contains actual accepted W, time and cumulative boundary.
        if(j==n/2)then
          write(tag,'(A,I1,A,I4.4)')'dae-',mode,'-',n
          open(newunit=unit,file=trim(tag)//'.bin',access='stream',form='unformatted',status='replace')
          write(unit)'S3D00001',a,kv,kl,hb,initial,w,external,j*dt
          close(unit)
          open(newunit=unit,file=trim(tag)//'.bin',access='stream',form='unformatted',status='old')
          read(unit)tag(1:8),restored_parameters,coldw,coldext,coldt
          close(unit)
          if(tag(1:8)/='S3D00001'.or.coldw/=w.or.coldext/=external.or.coldt/=j*dt)error stop 71
          if(any(restored_parameters/=[a,kv,kl,hb,initial]))error stop 73
        else if(j>n/2)then
          coldw=(coldw+g*hb*dt)/(1d0+g*dt/a)
          coldmacrohead=coldw/a
          coldhead=(kv*hb+kl*coldmacrohead)/(kv+kl)
          coldext=coldext+kv*(hb-coldhead)*dt
          if(coldw/=w.or.coldext/=external)error stop 72
        endif
      enddo
      write(*,'(2I8,7ES26.17)')mode,n,w,exact,abs(w-exact),external,balance,source_error,hm
    enddo
  enddo
end program
