program rising_abel_reference
  use iso_fortran_env,only:real64
  implicit none
  real(real64)::v(2048),dt,t,previous,level,a,c,r,b,exact,rate,erfcx
  integer::i,j,n,k
  a=.2_real64;c=.12_real64;r=.05_real64
  b=c*sqrt(acos(-1._real64))/(2*a)
  erfcx=exp(b*b)*erfc(b)
  exact=r/a*(2/(b*sqrt(acos(-1._real64)))+(erfcx-1)/(b*b))
  do k=3,11
    n=2**k;dt=1._real64/n;v=0;level=0
    do i=1,n
      t=i*dt;previous=0
      do j=1,i-1
        previous=previous+v(j)*c*(sqrt(t-(j-1)*dt)-sqrt(t-j*dt))
      enddo
      rate=(r-previous)/(a+c*sqrt(dt))
      v(i)=rate;level=level+rate*dt
    enddo
    write(*,'(I8,5ES26.17)')n,level,exact,abs(level-exact),a*level,r-a*level
  enddo
end program
