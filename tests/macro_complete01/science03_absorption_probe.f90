program science03_absorption_probe
 use MOD_arrays
 use MOD_grid
 use variables
 use MOD_MvG,only:cofgen
 use MOD_macropore,only:SorpFacParl
 implicit none
 integer::i,j,sgn,c
 real(8)::eps,centre,fi(macp),fit(madm),fo(madm,macp),fot(madm),fu(madm,macp),fut(madm),lev
 character(32)::option
 do i=1,numnod
  z(i)=-(i-.5d0)*2d0
 end do
 cofgen(9,:)=-10d0
 call get_command_argument(1,option)
 if(trim(option)=='HE0')cofgen(9,:)=0d0
 call get_command_argument(2,option)
 if(trim(option)=='UNIT_FACTOR')SorpFacParl=1d0
 do c=1,2
  ! Probe the actual source predicate, including its original 1e-8 offset.
  centre=merge(-10d0-1d-8,0d0,c==1)
  do j=3,11,2
   eps=10d0**(-j)
   do sgn=-1,1,2
    h=-11d0;h(3)=centre+sgn*eps
    theta=max(thetar,min(thetas,thetas+.001d0*h))
    fu=0d0;fut=0d0
    call ABSORPTION(1,2,fu,fut)
    fi=0d0;fit=0d0;fo=0d0;fot=0d0;lev=z(3)+h(3)
    call SATFLOW(0,2,3,3,lev,1,1d0,0d0,fi,fit,fo,fot)
    call SATFLOW(1,2,3,3,lev,1,1d0,0d0,fi,fit,fo,fot)
    call SATFLOW(2,2,3,3,lev,1,1d0,0d0,fi,fit,fo,fot)
    write(*,'(A,2(1X,ES24.16),1X,I3,3(1X,ES24.16))')'POINT',centre,eps,sgn,fu(2,3),fo(2,3),fu(2,3)+fo(2,3)
   end do
  end do
 end do
end program
