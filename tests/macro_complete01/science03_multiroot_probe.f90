program science03_multiroot_probe
 use MOD_arrays
 use MOD_grid
 use variables
 use MOD_MvG,only:cofgen
 use MOD_macropore
 implicit none
 integer::i,j,n,u
 real(8)::head,matrix,macro,eta,fi(macp),fit(madm),fo(madm,macp),fot(madm),fu(madm,macp),fut(madm),residual
 open(newunit=u,file='MULTIROOT_HEADS.txt',status='old');read(u,*)n
 dz=1d0;dt=.1d0;thetas=.4d0;thetar=.3d0;cofgen(9,:)=-10d0
 layer=1;layer(3)=2;k=0d0;k(3)=1.25d0;ksatfit=0d0;ksatfit(2)=1.25d0
 cdarcy=0d0;cdarcy(2,3)=.1d0;SorpMax=0d0;SorpMax(2)=.3d0
 ICpTpWaSrDm=2;ICpTpSatZon=4
 do i=1,numnod
  z(i)=-(i-.5d0)
 end do
 do j=1,n
  read(u,*)head
  matrix=.4d0+.001d0*min(head,0d0);macro=.43d0-matrix;eta=-3d0+macro/.02d0
  h=-11d0;h(3)=head;theta=max(thetar,min(thetas,thetas+.001d0*h))
  ZWaLevDm=eta;FrMpWalWet(:,2)=eta+2d0
  fu=0d0;fut=0d0;fi=0d0;fit=0d0;fo=0d0;fot=0d0
  call ABSORPTION(1,2,fu,fut)
  call SATFLOW(0,2,3,3,z(3)+head,2,eta+2d0,eta,fi,fit,fo,fot)
  call SATFLOW(1,2,3,3,z(3)+head,2,eta+2d0,eta,fi,fit,fo,fot)
  call SATFLOW(2,2,3,3,z(3)+head,2,eta+2d0,eta,fi,fit,fo,fot)
  residual=matrix-.390001d0-(fu(2,3)+fo(2,3)-fi(3))
  write(*,'(A,1X,I3,6(1X,ES24.16),1X,L2)')'ROOT',j,head,matrix,macro,fu(2,3)+fo(2,3)-fi(3),residual,matrix+macro-.43d0,FlEndSrpEvt(2,3)
 end do
 close(u)
end program
