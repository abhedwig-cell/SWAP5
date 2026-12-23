! Optional strict Newton stopping policy, separate from the pond physical model.
module mod_energy17_water_acceptance
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 character(*),parameter,public::ENERGY17_WATER_POLICY='ENERGY17_WATER_CLOSURE_V1'
 type,public::water_acceptance17_t
  logical::evaluated=.false.,closed=.false.
  real(real128),allocatable::cell_residual(:),cell_limit(:)
  real(real128)::column_residual=0,column_limit=0,pond_residual=0,pond_limit=0
 end type
 ! Scratch for the current original-reference worker, never persistent column state.
 type(water_acceptance17_t),save,public::last_water17
 public::assess_energy17_water
contains
 subroutine assess_energy17_water(dt,pde,dz,water0,water1,pond0,pond1,inlet,evaporation,runoff,top_flux,result)
  real(real64),intent(in)::dt,pde(:),dz(:),water0(:),water1(:)
  real(real64),intent(in)::pond0,pond1,inlet,evaporation,runoff,top_flux
  type(water_acceptance17_t),intent(out)::result
  real(real128)::scale,eps
  integer::i,n
  result=water_acceptance17_t();n=size(pde)
  if(n<1.or.any([size(dz),size(water0),size(water1)]/=n))return
  if(any(.not.ieee_is_finite([dt,pond0,pond1,inlet,evaporation,runoff,top_flux])))return
  if(dt<=0d0.or.any([pond0,pond1,inlet,evaporation,runoff]<0d0))return
  if(any(.not.ieee_is_finite(pde)).or.any(.not.ieee_is_finite(dz)).or. &
   any(.not.ieee_is_finite(water0)).or.any(.not.ieee_is_finite(water1)))return
  if(any(dz<=0d0).or.any(water0<0d0).or.any(water1<0d0))return
  allocate(result%cell_residual(n),result%cell_limit(n));eps=real(epsilon(1d0),real128)
  do i=1,n
   result%cell_residual(i)=real(dt,real128)*real(pde(i),real128)
   scale=max(real(tiny(1d0),real128),real(dz(i),real128)*(real(water0(i),real128)+real(water1(i),real128)))
   result%cell_limit(i)=0.25_real128*min(1.0e-10_real128,128*eps*scale)
  end do
  result%column_residual=sum(result%cell_residual);result%column_limit=result%cell_limit(1)
  result%pond_residual=real(pond1,real128)-real(pond0,real128)+real(evaporation,real128)- &
   real(inlet,real128)+real(runoff,real128)-real(top_flux,real128)
  scale=max(real(tiny(1d0),real128),real(pond0,real128)+real(pond1,real128)+real(inlet,real128)+ &
   real(evaporation,real128)+real(runoff,real128)+abs(real(top_flux,real128)))
  result%pond_limit=0.25_real128*min(1.0e-10_real128,128*eps*scale)
  result%evaluated=.true.
  result%closed=all(abs(result%cell_residual)<=result%cell_limit).and. &
   abs(result%column_residual)<=result%column_limit.and.abs(result%pond_residual)<=result%pond_limit
 end subroutine
end module
