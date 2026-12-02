module science03_reference_gauss
  use iso_fortran_env,only:real128
  implicit none
  private
  public::gauss_rule
contains
  subroutine gauss_rule(n,nodes,weights)
    integer,intent(in)::n
    real(real128),intent(out)::nodes(:),weights(:)
    real(real128)::z,old,p0,p1,p2,derivative,pi
    integer::i,j,iteration
    if(n<1.or.size(nodes)<n.or.size(weights)<n)error stop 'Native Gauss sizes'
    pi=acos(-1._real128)
    do i=1,(n+1)/2
      z=cos(pi*(real(i,real128)-.25_real128)/(real(n,real128)+.5_real128))
      do iteration=1,64
        p0=1;p1=z
        do j=2,n
          p2=((2*j-1)*z*p1-(j-1)*p0)/j;p0=p1;p1=p2
        enddo
        derivative=n*(z*p1-p0)/(z*z-1);old=z;z=z-p1/derivative
        if(abs(z-old)<=8*epsilon(z))exit
      enddo
      if(iteration>64)error stop 'Native Gauss convergence'
      p0=1;p1=z
      do j=2,n
        p2=((2*j-1)*z*p1-(j-1)*p0)/j;p0=p1;p1=p2
      enddo
      derivative=n*(z*p1-p0)/(z*z-1)
      nodes(i)=-z;nodes(n+1-i)=z;weights(i)=2/((1-z*z)*derivative*derivative);weights(n+1-i)=weights(i)
    enddo
    if(abs(sum(weights(1:n))-2)>1000*n*epsilon(z))error stop 'Native Gauss constant integral'
    if(any(weights(1:n)<=0))error stop 'Native Gauss positive weights'
  end subroutine
end module
