! Diagnose representability using the actual exhausted values read at runtime.
! This is an equation component, never an accepted model trajectory.
program coefficient57_scalar_inverse_probe
use ieee_arithmetic,only:ieee_is_finite,ieee_next_after
implicit none
real(8)::theta,cmsy,bdenskf,bdenskfcref,cref,frexp,cml,dz,candidate,residual,target
integer::k,j,admissible
read(*,*)theta,cmsy,bdenskf,bdenskfcref,cref,frexp,cml,dz
if(.not.all(ieee_is_finite([theta,cmsy,bdenskf,bdenskfcref,cref,frexp,cml,dz])))error stop 'Nonfinite scalar inverse fixture'
if(min(theta,cmsy,bdenskf,bdenskfcref,cref,frexp,cml,dz)<=0d0)error stop 'Invalid scalar inverse fixture'
target=1d-12/113d0;admissible=0
write(*,'(a,9(1x,es26.18e3))')'ACTUAL_EXHAUSTED_CDE_INPUT',theta,cmsy,bdenskf,bdenskfcref,cref,frexp,cml,dz,target
do k=-3,3
 candidate=cml
 do j=1,abs(k)
  if(k<0)then
   candidate=ieee_next_after(candidate,0d0)
  else
   candidate=ieee_next_after(candidate,huge(candidate))
  end if
 end do
 residual=(theta*candidate+bdenskfcref*(candidate/cref)**frexp-cmsy)*dz
 write(*,'(a,1x,i0,2(1x,es26.18e3),1x,l1)')'ACTUAL_CDE_NEIGHBOUR',k,candidate,residual,abs(residual)<=target
 if(abs(residual)<=target)admissible=admissible+1
 if(k==0.and.abs(residual)<=target)error stop 'Original exhausted value unexpectedly converged'
end do
if(admissible==0)error stop 'No representable neighbour meets unchanged cell target'
write(*,'(a)')'REPRESENTABLE_NEIGHBOUR_MEETS_UNCHANGED_CDE_TARGET_COMPONENT_PASS'
end program
