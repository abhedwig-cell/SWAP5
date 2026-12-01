! Independently integrate pointwise wall max, using the actual original soil ABI.
program epoch_reference
  use iso_c_binding
  implicit none
  interface
    subroutine soil_init() bind(C,name='science03_soil_init')
    end subroutine
    subroutine soil_eval(node,h,theta,k,c) bind(C,name='science03_soil_eval')
      import c_int,c_double
      integer(c_int),value::node
      real(c_double),value::h
      real(c_double),intent(out)::theta,k,c
    end subroutine
  end interface
  character(2048) file
  integer i,j,work
  integer,parameter::n=256
  real(8) oldm,oldw,dt,age,smax,alpha,factor,lo,hi,h,f,theta,k,c,m,w,z,v,phi,e,jrate,x,weight,bound
  call get_command_argument(1,file)
  open(10,file=trim(file),status='old')
  read(10,*)oldm,oldw,dt,age,smax,alpha,factor
  close(10)
  call soil_init()
  lo=-100d0;hi=0d0;work=0
  do i=1,64
    h=(lo+hi)/2d0
    call soil_eval(1_c_int,h,theta,k,c);work=work+1
    m=.95d0*theta;v=.001d0*(-100d0-h)
    w=oldw+oldm-m+dt*v
    if(w>oldw)then
      f=w-oldw
    else if(w<0d0)then
      f=w
    else
      z=w/.05d0
      phi=.4d0*sqrt(.95d0)*smax*((.405d0-theta)/.35d0)**alpha/(2d0*sqrt(age))
      e=.12d0*k*(1d0-(1d0-factor)*((.405d0-theta)/.35d0)**alpha)
      jrate=0d0
      do j=0,n
        x=z*j/n;weight=1d0
        if(j==0.or.j==n)weight=.5d0
        jrate=jrate+weight*max(phi,e*(z-h-x))*z/n
        work=work+1
      enddo
      f=oldm-m+dt*v+dt*jrate
      if(abs(f)<2d-16)exit
    endif
    if(work>20000)stop 3
    if(f>0d0)then
      lo=h
    else
      hi=h
    endif
  enddo
  if(i>64.or.work>20000)stop 4
  bound=dt*e*(z/n)**2/8d0
  write(*,'(9ES26.17,I8)') h,theta,m,w,dt*jrate,dt*v,f,bound,phi,work
end program
