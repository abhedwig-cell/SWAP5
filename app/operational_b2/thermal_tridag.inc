
! Same native Thomas elimination, one factorization for several RHS.
! Existing TRIDAG remains byte-for-byte unchanged in this proposal.
subroutine tridag_prepare_response(n,a,b,c,pivot,gam,ierror)
  implicit none
  integer,intent(in)::n
  real(8),intent(in)::a(n),b(n),c(n)
  real(8),intent(out)::pivot(n),gam(n)
  integer,intent(out)::ierror
  integer::i
  real(8),parameter::small=0.3d-37
  ierror=0
  if(abs(b(1))<small)then
    ierror=1000
    return
  endif
  pivot(1)=b(1)
  gam(1)=0d0
  do i=2,n
    gam(i)=c(i-1)/pivot(i-1)
    pivot(i)=b(i)-a(i)*gam(i)
    if(abs(pivot(i))<small)then
      ierror=1000+i
      return
    endif
  enddo
end subroutine tridag_prepare_response

subroutine tridag_apply_response(n,a,pivot,gam,r,u)
  implicit none
  integer,intent(in)::n
  real(8),intent(in)::a(n),pivot(n),gam(n),r(n)
  real(8),intent(out)::u(n)
  integer::i
  u(1)=r(1)/pivot(1)
  do i=2,n
    u(i)=(r(i)-a(i)*u(i-1))/pivot(i)
  enddo
  do i=n-1,1,-1
    u(i)=u(i)-gam(i+1)*u(i+1)
  enddo
end subroutine tridag_apply_response
