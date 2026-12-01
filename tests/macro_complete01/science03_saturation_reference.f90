program saturation_reference
  use iso_fortran_env,only:real64
  implicit none
  type state
    real(real64)::t,m,z,b
    logical::sat
  end type
  type(state)::warm,cold
  real(real64),parameter::A=.2_real64,R=.05_real64,kv=.1_real64,Hb=.5_real64,C=.1_real64,Ms=.4_real64,M0=.35_real64
  real(real64)::kl,dt,event,actual_event,err,alpha,u0,expected
  integer::mode,k,n,j,q
  character(80)::label
  do mode=1,2
    kl=0
    if(mode==2)kl=.04_real64
    do k=3,8
      n=2**k;dt=1._real64/n;warm=state(0._real64,M0,0._real64,0._real64,.false.)
      actual_event=-1;err=0
      do j=1,n
        call advance(warm,j*dt,event)
        if(event>=0)actual_event=event
        err=max(err,abs(warm%m+A*warm%z-M0-R*warm%t-warm%b))
        if(j>n/2)then
          call advance(cold,j*dt,event)
          if(cold%t/=warm%t.or.cold%m/=warm%m.or.cold%z/=warm%z.or.cold%b/=warm%b.or.(cold%sat.neqv.warm%sat))error stop 71
        endif
        if(j==n/2.or.j==n-1)then
          write(label,'(A,I1,A,I4.4,A,I4.4)')'event-',mode,'-',n,'-',j
          call restart(warm,cold,trim(label)//'.bin')
        endif
      enddo
      write(*,'(A,2I8,5ES26.17)')'PATH',mode,n,warm%m,warm%z,warm%b,actual_event,err
    enddo
  enddo
  do k=1,4
    alpha=0
    if(k==2)alpha=.25_real64
    if(k==3)alpha=.5_real64
    if(k==4)alpha=1._real64
    do q=0,1
      u0=.5_real64*q
      expected=.4_real64*.3_real64*(.4_real64*.1_real64/.35_real64)**alpha &
               *(1-u0**(1+alpha))/(1+alpha)
      write(*,'(A,I8,3ES26.17)')'LEFT',q,alpha,u0,expected
    enddo
  enddo
contains
  subroutine advance(s,ending,event)
    type(state),intent(inout)::s
    real(real64),intent(in)::ending
    real(real64),intent(out)::event
    real(real64)::step,lo,hi,tau,e,z_event,deficit,d,aa,bb,cc,root,theta,head
    integer::iteration
    event=-1;step=ending-s%t
    if(.not.s%sat)then
      deficit=Ms-s%m
      z_event=s%z+(step*(R+kv*Hb)-deficit)/A
      e=step*(kv*Hb+kl*z_event*z_event/2)-deficit
      if(z_event>=0.and.e>=-2e-14_real64)then
        lo=0;hi=step
        do iteration=1,64
          tau=(lo+hi)/2
          z_event=s%z+(tau*(R+kv*Hb)-deficit)/A
          e=-deficit
          if(z_event>=0)e=tau*(kv*Hb+kl*z_event*z_event/2)-deficit
          if(e>=0)then
            hi=tau
          else
            lo=tau
          endif
          if(abs(e)<=2e-14_real64.and.hi-lo<=1e-12_real64)exit
        enddo
        if(iteration>64)error stop 72
        s%t=s%t+tau;s%m=Ms;s%z=z_event;s%b=s%b+tau*kv*Hb;s%sat=.true.
        event=s%t;step=ending-s%t
      else
        d=1+step*kv/C
        theta=(s%m+A*s%z+step*(R+kv*(Hb+Ms/C)))/d
        aa=kl*(.5_real64+A/(d*C));bb=A/step-kl*(theta-Ms)/C;cc=-A*s%z/step-R
        if(kl==0)then
          root=-cc/bb
        else
          root=-2*cc/(bb+sqrt(bb*bb-4*aa*cc))
        endif
        theta=theta-A*root/d;head=(theta-Ms)/C
        s%z=root;s%m=theta;s%b=s%b+step*kv*(Hb-head);s%t=ending
        return
      endif
    endif
    if(step>0)then
      aa=A*kl/step+kv*kl/2
      bb=A*kv/step-A*kl*s%z/step-kv*kl*Hb-R*kl
      cc=-A*kv*s%z/step-R*kv
      if(kl==0)then
        root=s%z+R*step/A
      else if(bb>=0)then
        root=-2*cc/(bb+sqrt(bb*bb-4*aa*cc))
      else
        root=(-bb+sqrt(bb*bb-4*aa*cc))/(2*aa)
      endif
      head=(kv*Hb+kl*root*root/2)/(kv+kl*root)
      s%z=root;s%m=Ms;s%b=s%b+step*kv*(Hb-head);s%t=ending
    endif
  end subroutine
  subroutine restart(s,target,path)
    type(state),intent(in)::s
    type(state),intent(out)::target
    character(*),intent(in)::path
    integer::unit
    character(8)::magic
    real(real64)::pars(9)
    open(newunit=unit,file=path,access='stream',form='unformatted',status='replace')
    write(unit)'S3Q00001',A,R,kv,Hb,C,Ms,M0,kl,dt,s
    close(unit)
    open(newunit=unit,file=path,access='stream',form='unformatted',status='old')
    read(unit)magic,pars,target
    close(unit)
    if(magic/='S3Q00001'.or.any(pars/=[A,R,kv,Hb,C,Ms,M0,kl,dt]))error stop 73
  end subroutine
end program
