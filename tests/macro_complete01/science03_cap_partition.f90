program cap_partition
  use MOD_arrays
  use MOD_grid
  use variables
  use MOD_macropore
  implicit none
  integer::i,j,mode
  real(8)::f,fu(madm,macp),fut(madm)
  SwDarcy=0;SorpAlfa=0d0;SorpMax=.3d0;theta=.2d0
  ICpTpWaSrDm=1;ICpBtDm=1;ICpBtDmPot=1
  do i=0,2
    f=2d0**(-i)
    do j=1,3
      dt=10d0**(-12+4*(j-1))
      do mode=1,2
        dz=1d0;FrMpWalWet=f
        if(mode==2)then
          dz=f;FrMpWalWet=1d0
        endif
        TimAbsCumDmCp=0d0;ThtSrpRefDmCp=.4d0;SorpDmCp=0d0
        fu=0d0;fut=0d0
        call ABSORPTION(1,2,fu,fut)
        write(*,'(3I5,3ES26.17)')i,j,mode,f,dt,fu(2,1)
      enddo
    enddo
  enddo
end program
