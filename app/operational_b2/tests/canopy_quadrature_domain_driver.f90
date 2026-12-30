program bounded_growth_oracle
 use iso_fortran_env,only:real64,real128
 use mod_b2_canopy_interval
 implicit none
 type(b2_canopy_interval_result_t)::r
 real(real64)::s,c,a,d,wet,dry,error,maxerror,oracle_mean,oracle_end
 real(real64),parameter::ds(10)=[1d-8,9.999999d-5,1d-4,2d-4,1d-3,.1d0,.5d0,1d0,nearest(1d0,2d0),nearest(1d0,-2d0)]
 real(real128)::mq,eq,aa,dd,ss,cc,u,phi,psi,initial,y,lr
 integer::j,k,n
 character(8)::argument
 logical::stable
 call get_command_argument(1,argument);stable=trim(argument)=='stable';maxerror=0
 do j=1,16
  c=.24d0;s=.01d0;a=.003d0
  if(j<=10)then
   d=ds(j)
  else
   d=2d-4;a=1
   if(j==11)s=c-1d-7
   if(j==12)s=c-.01d0
   if(j==13)then
    s=.01d0;a=.2d0;d=1
   endif
   if(j==14)then
    s=.01d0;a=.2d0;d=nearest(1d0,2d0)
   endif
   if(j==15)s=c
   if(j==16)then
    s=nearest(0d0,1d0);a=0;d=.02d0
   endif
  endif
  dry=-a;wet=dry-d*c
  call trial_b2_canopy_signed_interval(s,0d0,wet,dry,c,r)
  if(r%status/=B2_CANOPY_OK)error stop 'native domain rejected'
  ss=real(s,real128);cc=real(c,real128);aa=real(a,real128)
  dd=-(real(wet,real128)-real(dry,real128))/cc
  call momentsq(dd,phi,psi);eq=ss*exp(dd)+aa*phi
  if(eq<=cc)then
   mq=ss*phi+aa*psi
  else
   initial=aa+dd*ss;y=dd*(cc-ss)/initial
   lr=1
   if(y/=0)lr=log(1+y)/y
   u=(cc-ss)/initial*lr
   call momentsq(dd*u,phi,psi)
   mq=u*(ss*phi+aa*u*psi)+(1-u)*cc;eq=cc
  endif
  oracle_mean=real(mq/cc,real64);oracle_end=real(eq,real64)
  error=max(abs(r%mean_wet_fraction-oracle_mean),abs(r%storage_end_mm-oracle_end)/c)
  maxerror=max(maxerror,error)
  print *, 'DOMAIN',j,d,r%storage_end_mm,r%mean_wet_fraction,oracle_end,oracle_mean,error
  if(stable.and.error>32*epsilon(1d0))error stop 'stable oracle deviation'
  if(j==16.and.r%storage_end_mm<=0)error stop 'subnormal discarded'
 enddo
 open(91,file='unsigned.dat',access='stream',form='unformatted',status='replace')
 do k=1,20
  s=.01d0*mod(k,20);c=.24d0;a=.02d0*mod(k,5);wet=.02d0*mod(k,7)
  call trial_b2_canopy_signed_interval(s,a,wet,0d0,c,r)
  write(91)r%status,r%mean_wet_fraction,r%storage_end_mm,r%evaporation_mm,r%dew_mm,r%overflow_mm,r%wet_vapor_mm,r%dry_condensation_mm
 enddo
 close(91)
 print *, 'MAX_DOMAIN_ERROR',maxerror
contains
 subroutine momentsq(x,ph,ps)
  real(real128),intent(in)::x
  real(real128),intent(out)::ph,ps
  real(real128)::tp,tq,np,nq
  integer::i
  ph=1;ps=.5_real128;tp=1;tq=.5_real128
  do i=1,128
   tp=tp*x/real(i+1,real128);tq=tq*x/real(i+2,real128)
   np=ph+tp;nq=ps+tq
   if(np==ph.and.nq==ps)exit
   ph=np;ps=nq
  enddo
 end subroutine
end program
