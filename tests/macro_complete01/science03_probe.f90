program science03_probe
 use MOD_arrays
 use MOD_grid
 use variables
 use MOD_gwl,only:calcgwl,no_deltaGWL_warning
 implicit none
 integer::nn(5)=[9,17,33,65,129],i,j,sgn,k,n,step
 real(8)::eps,volume(macp),floor0,air,volundr,dt,mm,ww,delta,cm,cp,conductance,g,mp,qold,qnew
 external::volundr
 no_deltaGWL_warning=.true.
 do j=1,5
  numnod=nn(j)
  do i=1,numnod
   dz(i)=10d0/numnod;z(i)=-(i-.5d0)*dz(i);zbotcp(i)=-i*dz(i)
   disnod(i)=dz(i);thetas(i)=.45d0
  end do
  disnod(1)=.5d0*dz(1);disnod(numnod+1)=.5d0*dz(numnod)
  do k=4,10,2
   eps=10d0**(-k)
   do sgn=-1,1,2
    h(1:numnod)=(z(1:numnod)+5d0)**2/25d0+sgn*eps
    theta(1:numnod)=thetas(1:numnod)-.01d0*max(-h(1:numnod),0d0)
    volume=0d0;volume(1:numnod)=.02d0*dz(1:numnod)
    call calcgwl()
    floor0=volundr(gwl,-10d0,numnod,volume)
    air=sum((thetas(1:numnod)-theta(1:numnod))*dz(1:numnod))
    write(*,'(A,1X,I5,1X,ES24.16,1X,I3,3(1X,ES24.16))')'GWL',numnod,eps,sgn,gwl,floor0,air
   end do
  end do
 end do
 cm=.4d0;cp=.1d0;conductance=.2d0
 do j=0,8
  n=2**j;dt=1d0/n;mm=.08d0;ww=.08d0
  do step=1,n
   delta=dt*conductance*(ww/cp-mm/cm)/(1d0+dt*conductance*(1d0/cm+1d0/cp))
   mm=mm+delta;ww=ww-delta
  end do
  write(*,'(A,1X,I5,3(1X,ES24.16))')'RES',n,mm,ww,mm+ww-.16d0
 end do
 mp=-2d0
 do j=1,5
  n=nn(j);dt=10d0/n
  do sgn=-1,1,2
   g=-5d0+sgn*1d-9
   qold=0d0;qnew=0d0
   do i=1,n
    qold=qold+cell_mask(-10d0+(i-1)*dt,-10d0+i*dt,g,mp)
    qnew=qnew+overlap(-10d0+(i-1)*dt,-10d0+i*dt,g,mp)
   end do
   write(*,'(A,1X,I5,1X,I3,2(1X,ES24.16))')'WALL',n,sgn,qold,qnew
  end do
 end do
contains
 real(8) function primitive(y,d,b)
  real(8),intent(in)::y,d,b
  real(8)::cut
  cut=d/b
  if(y<=cut)then
   primitive=d*y
  else
   primitive=d*cut+.5d0*b*(y*y-cut*cut)
  end if
 end function
 real(8) function overlap(lo,hi,g,mp) result(q)
  real(8),intent(in)::lo,hi,g,mp
  real(8)::a,b,d,top
  d=.02d0*(mp-g);top=min(hi,mp);q=0d0
  if(top<=lo)return
  q=d*max(0d0,min(top,g)-lo)
  a=max(lo,g);b=top
  if(b>a)q=q+primitive(b-g,d,.03d0)-primitive(a-g,d,.03d0)
 end function
 real(8) function cell_mask(lo,hi,g,mp) result(q)
  real(8),intent(in)::lo,hi,g,mp
  real(8)::middle,d,top
  middle=.5d0*(lo+hi);d=.02d0*(mp-g);top=min(hi,mp);q=0d0
  if(top<=lo)return
  ! Manufactured counterpart of original selectors; not full ABSORPTION/SATFLOW.
  if(g-middle>=0d0)then
   ! Original SATFLOW outflow does not apply the matrix partial-cell fraction.
   ! Its inflow branch does. This manufactured selector follows the outflow case.
   q=d*(top-lo)
  else if(.not.(lo<g.and.g<=hi))then
   q=max(.03d0*(middle-g),d)*(top-lo)
  end if
 end function
end program
