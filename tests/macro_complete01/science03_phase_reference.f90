! Independent quad-precision saturated stock polynomials, no Python owner call.
program phase_reference
  use iso_fortran_env,only:real128
  implicit none
  integer,parameter::q=real128
  integer option,i
  real(q) K,g,C,R,dt,oldz,E,H,L,a,b,cc,z,head,wet,dry,lo,hi,mid,f,d,den
  character(2048) path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old')
  read(10,*) option,K,g,C,R,dt,oldz
  close(10)
  E=12._q*K/100._q;H=24._q*K/100._q
  L=C*oldz+dt*(R+g*.5_q)
  if(option==1)then
    ! Multiply the rational water equation by its positive linear denominator.
    a=C*(E-H)+dt*g*E/2._q
    b=C*(g+H)-L*(E-H)
    cc=-L*(g+H)+dt*g*g*.5_q
    z=-2._q*cc/(b+sqrt(b*b-4._q*a*cc))
  else
    ! The Ernst denominator produces a quartic. Its zeros on the physical
    ! bracket coincide with those of the independently certified stock law.
    lo=oldz;hi=1._q
    do i=1,128
      mid=(lo+hi)/2._q
      if(mid==lo.or.mid==hi)exit
      d=1._q-mid
      den=12.5_q+d*d+10._q*log(10._q)/acos(-1._q)*d
      f=(C*mid-L)*((g+E*mid)*den+K*d)+dt*g*(g*.5_q+E*mid*mid/2._q)*den
      if(f>0)then
        hi=mid
      else
        lo=mid
      endif
    enddo
    z=(lo+hi)/2._q
  endif
  if(z<oldz.or.z>1._q)stop 2
  d=1._q-z
  if(option==1)then
    H=H*d
  else
    H=K*d/(12.5_q+d*d+10._q*log(10._q)/acos(-1._q)*d)
  endif
  head=(g*.5_q+E*z*z/2._q)/(g+E*z+H)
  wet=E*(z*z/2._q-head*z);dry=-H*head
  write(*,'(6ES44.33E3)') z,head,C*z,dt*(wet+dry),dt*g*(.5_q-head), &
      C*(z-oldz)-dt*(R+g*(.5_q-head))
end program
