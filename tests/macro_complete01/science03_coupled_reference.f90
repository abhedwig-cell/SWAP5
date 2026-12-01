! Independent fixed-step RK4 common-stock path, no Python/native code reused.
program coupled_reference
  use iso_fortran_env, only: real64
  implicit none
  integer :: nwall,nstep,mode,refine,j,k,s,segments
  real(real64) :: m,old,dt,left,right,u,du,a,b,c,d,ages(32),s0(32),on(32),cuts(34),v
  logical :: wet(32)
  do mode=1,3
    nwall=1
    if(mode==2)nwall=8
    if(mode==3)nwall=32
    do refine=1,4
      nstep=64*4**(refine-1)
      m=.2_real64; wet=.false.; ages=0; s0=0
      on=0
      if(mode>1)then
        do j=1,nwall
          on(j)=(real(j,real64)-.5_real64)/real(nwall,real64)
        enddo
      endif
      cuts(1)=0
      segments=1
      do j=1,nwall
        if(on(j)>0)then
          segments=segments+1
          cuts(segments)=on(j)
        endif
      enddo
      cuts(segments+1)=1
      do s=1,segments
        left=cuts(s);right=cuts(s+1)
        do j=1,nwall
          if(on(j)==left)then
            wet(j)=.true.
            s0(j)=.03_real64*sqrt((.4_real64-m)/.35_real64)
          endif
          ages(j)=max(left-on(j),0._real64)
        enddo
        du=sqrt(right-left)/real(nstep,real64)
        do k=1,nstep
          u=real(k-1,real64)*du
          a=rhs(u,m)
          b=rhs(u+du/2,m+du*a/2)
          c=rhs(u+du/2,m+du*b/2)
          d=rhs(u+du,m+du*c)
          m=m+du*(a+2*b+2*c+d)/6
        enddo
      enddo
      write(*,'(3I8,3ES26.17)')mode,nwall,nstep,m,.35_real64-m,m-.2_real64
    enddo
  enddo
contains
  function rhs(u,m) result(value)
    real(real64),intent(in)::u,m
    real(real64)::value,hm,hw,darcy,age,ratio,reference,phi
    integer::i
    hm=(m-.4_real64)/.1_real64;hw=(.35_real64-m)/.2_real64
    darcy=.01_real64*(1-.067_real64*sqrt(-hm))*max(hw-hm,0._real64)
    value=0
    do i=1,nwall
      if(.not.wet(i))cycle
      age=ages(i)+u*u
      reference=.4_real64+.4_real64*s0(i)*sqrt(age)
      ratio=1
      if(age>0)ratio=u/sqrt(age)
      phi=.4_real64*.03_real64*sqrt((reference-m)/.35_real64)*ratio
      value=value+max(phi,2*u*darcy)/real(nwall,real64)
    enddo
  end function
end program
