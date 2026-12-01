! Independent analytic integrals for the manufactured memory problem.
program memory_reference
 implicit none
 integer::j,n,k
 real(8)::ts,tr,sm,alpha,gamma,depth,theta,contrast,deficit,s0,b,x,a,amount,theory,meanage
 ts=.4d0;tr=.05d0;sm=.3d0;alpha=.5d0;gamma=.4d0;depth=1d0;theta=.3d0
 contrast=ts-tr;deficit=ts-theta;s0=sm*(deficit/contrast)**alpha;b=gamma*s0
 write(*,'(A,1X,I5,3(1X,ES24.16))')'FIXED',1,integral(1d0,b),depth*b,1d0
 do k=2,7
  n=2**k;amount=0d0;theory=0d0;meanage=0d0
  do j=1,n
   x=(j-.5d0)/n;a=1d0-x
   amount=amount+integral(a,b)/n
   theory=theory+depth*b*sqrt(a)/n
   meanage=meanage+a/n
  end do
  write(*,'(A,1X,I5,3(1X,ES24.16))')'WET',n,amount,theory,meanage
  write(*,'(A,1X,I5,3(1X,ES24.16))')'DRY',n,amount,theory,0d0
  amount=0d0
  do j=1,n
   x=(j-.5d0)/n;a=1d0-x
   amount=amount+maximum(a,.08d0)/n
  end do
  write(*,'(A,1X,I5,3(1X,ES24.16))')'WETMAX',n,amount,theory,meanage
 end do
 write(*,'(A,1X,I5,3(1X,ES24.16))')'PULSE',8,integral(.25d0,b)+integral(.5d0,b),depth*b*(sqrt(.25d0)+sqrt(.5d0)),.5d0
 write(*,'(A,1X,I5,3(1X,ES24.16))')'DARCY',1,maximum(1d0,1d0),depth*b,1d0
 write(*,'(A,1X,I5,3(1X,ES24.16))')'MAX',1,maximum(1d0,.08d0),depth*b,1d0
 write(*,'(A,1X,I5,3(1X,ES24.16))')'VARIABLE',1,integral(1d0,b-.01d0),depth*b,1d0
 sm=.5d0;alpha=0d0;s0=sm;b=gamma*s0
 write(*,'(A,1X,I5,3(1X,ES24.16))')'ALPHA0',1,maximum(1d0,.27d0),depth*b,1d0
contains
 real(8) function integral(age,coefficient)
  real(8),intent(in)::age,coefficient
  real(8)::power
  power=1d0+alpha
  integral=depth*gamma*sm*((deficit+coefficient*sqrt(age))**power-deficit**power)/(coefficient*contrast**alpha*power)
 end function
 real(8) function maximum(age,darcy)
  real(8),intent(in)::age,darcy
  real(8)::u,r,cross
  if(alpha==0d0)then
   cross=depth*gamma*sm/(2d0*darcy)
  else
   r=2d0*darcy*contrast**alpha/(depth*gamma*sm)
   cross=(b+sqrt(b*b+4d0*r*r*deficit))/(2d0*r*r)
  end if
  u=min(sqrt(age),cross)
  maximum=integral(u*u,b)+darcy*max(0d0,age-u*u)
 end function
end program
