program science03_clock_probe
 use MOD_arrays
 use MOD_grid
 use variables
 use MOD_macropore
 use MOD_MvG,only:cofgen
 implicit none
 integer::i,j,n,mode,step,resets
 real(8)::fu(madm,macp),fut(madm),amount,age
 dz=1d0;thetas=.4d0;thetar=.05d0;cofgen(9,:)=-10d0
 layer=1;layer(3)=2;k=0d0;k(3)=.25d0
 SorpMax=0d0;SorpMax(2)=.5d0;SorpAlfa=0d0;SorpFacParl=1d0
 ICpTpWaSrDm=1;ICpTpSatZon=4;ZWaLevDm=0d0
 do i=1,numnod
  z(i)=-(i-.5d0)
 end do
 h=-11d0;theta=thetas+.001d0*h
 do mode=1,2
  do j=6,13
   n=2**j;dt=1d0/n;amount=0d0;resets=0
   TimAbsCumDmCp=0d0;ThtSrpRefDmCp=0d0;SorpDmCp=0d0
   do step=1,n
    AwlCorFac=1d0
    call ABSORPTION(1,2,fu,fut)
    amount=amount+fu(2,3)
    ! Scalar accepted-history branch copied from original MACROSTATE.
    ! Mode2 is explicitly changed: continuous wet-contact age, no flag reset.
    if(mode==1.and.FlEndSrpEvt(2,3))then
     TimAbsCumDmCp(2,3)=0d0;SorpDmCp(2,3)=0d0;ThtSrpRefDmCp(2,3)=0d0;resets=resets+1
    else
     age=TimAbsCumDmCp(2,3)
     ThtSrpRefDmCp(2,3)=ThtSrpRefDmCp(2,3)+AwlCorFac(3)*FrMpWalWet(2,3)*PpDmCp(2,3)*(4d0/DiPoCp(3))*SorpDmCp(2,3)*(sqrt(age+dt)-sqrt(age))
     TimAbsCumDmCp(2,3)=age+dt
    end if
   end do
   write(*,'(A,2(1X,I6),2(1X,ES24.16),1X,I6)')'CLOCK',mode,n,amount,TimAbsCumDmCp(2,3),resets
  end do
 end do
end program
