! Test-only GNU link wrapper. All original numerical objects stay literal.
subroutine matrix115(n,a,b,c,r,u,ierror) bind(C,name='__wrap_tridag_')
 use iso_c_binding,only:c_int,c_double
 use iso_fortran_env,only:int64
 use MOD_grid,only:numnod
 use variables,only:t1900,dt,h,theta,thetm1,k,dimoca,kmean,pond,pondm1,qtop,qbot,runon,runots,epd,reva
 implicit none
 integer(c_int),intent(in)::n
 real(c_double),intent(in)::a(n),b(n),c(n),r(n)
 real(c_double),intent(out)::u(n)
 integer(c_int),intent(out)::ierror
 integer(int64),save::calls=0
 integer::unit
 interface
  subroutine original(n,a,b,c,r,u,ierror) bind(C,name='__real_tridag_')
   import c_int,c_double
   integer(c_int),intent(in)::n
   real(c_double),intent(in)::a(n),b(n),c(n),r(n)
   real(c_double),intent(out)::u(n)
   integer(c_int),intent(out)::ierror
  end subroutine
 end interface
 calls=calls+1
 ! Representation copy only: no floating arithmetic or physical-state mutation.
 ! Caller context may be stale for a non-HeadCalc call; the matrix is always
 ! the actual current TRIDAG input. This is not a full private-state snapshot.
 open(newunit=unit,file='tridag-entries115.bin',access='stream',form='unformatted', &
  status='unknown',position='append',action='write')
 write(unit)'S5G11501',int(n,int64),calls,int(numnod,int64),t1900,dt
 write(unit)a,b,c,r
 write(unit)h(1:numnod),theta(1:numnod),thetm1(1:numnod),k(1:numnod),dimoca(1:numnod),kmean(1:numnod+1)
 write(unit)pond,pondm1,qtop,qbot,runon,runots,epd,reva
 close(unit)
 call original(n,a,b,c,r,u,ierror)
end subroutine
