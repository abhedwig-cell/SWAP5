! Independent explicit evolution, NOT the endpoint three-root nonlinear solve.
program causal_euler
 implicit none
 integer::j,k,n
 real(8)::matrix,macro,dt,q,x,delta,event,err
 do k=10,14
  n=2**k;dt=.1d0/n;matrix=.390001d0;event=-1d0;err=0d0
  do j=1,n
   if(matrix==.4d0)cycle
   x=(.4d0-matrix)/.001d0
   q=.1d0*(1d0-.067d0*sqrt(x))*(1d0+1.05d0*x)
   delta=min(q*dt,.4d0-matrix)
   if(delta==.4d0-matrix)then
    event=(j-1)*dt+(.4d0-matrix)/q;matrix=.4d0
   else
    matrix=matrix+delta
   end if
   macro=.43d0-matrix;err=max(err,abs(matrix+macro-.43d0))
  end do
  write(*,'(A,1X,I6,4(1X,ES24.16))')'EULER',n,event,matrix,.43d0-matrix,err
 end do
end program
