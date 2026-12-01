! Actual SHRINKPAR/SHRINK/MPVOLUME(1), original eight Andelst soil rows.
program shrink_probe
  use MOD_macropore
  use MOD_grid, only: numnod,layer,dz,z
  use variables, only: theta,thetas,thetm1,thetsl
  implicit none
  integer il,k,idir
  real(8) values(6),vsh
  real(8),parameter :: ts(8)=[.405d0,.405d0,.393d0,.395d0,.444d0,.442d0,.525d0,.525d0]
  real(8),parameter :: tc(8)=[.385d0,.385d0,.354d0,.375d0,.422d0,.420d0,.499d0,.499d0]
  real(8),parameter :: pa(8)=[.343d0,.343d0,.415d0,.400d0,.412d0,.406d0,.495d0,.495d0]
  real(8),parameter :: pb(8)=[.5390d0,.5392d0,.6350d0,.6400d0,.7840d0,.6883d0,.9000d0,.9000d0]
  numnod=1
  NumDm=2
  IcTopMp=1
  NnCrAr=1
  NodGwlFlCpZo=1
  ICpBtDmPot=1
  dz(1)=1.d0
  z(1)=-.5d0
  PpDmCp=.5d0
  DiPoCp=10.d0
  VlMpStCp=.05d0
  FrArMtrx=.95d0
  do il=1,8
    layer(1)=il
    thetsl(il)=ts(il)
    thetas(1)=ts(il)
    ThetCrMp(il)=tc(il)
    SwSoilShr(il)=1
    SwShrInp(il)=2
    ShrParA(il)=pa(il)
    ShrParB(il)=pb(il)
    GeomFac(il)=3.d0
    call SHRINKPAR(2,il)
    SubsidCpMin(1)=SHRINK(il,tc(il))
    values=[.1d0,tc(il)-.001d0,tc(il),tc(il)+.001d0, &
      (tc(il)+ts(il))/2,ts(il)-.00005d0]
    do k=1,6
      do idir=0,1
        theta(1)=values(k)
        if(idir==0) then
          thetm1(1)=theta(1)+.001d0
          VlMpDyCp=0.d0
        else
          thetm1(1)=theta(1)-.001d0
          VlMpDyCp=.01d0
        endif
        vsh=SHRINK(il,theta(1))
        call MPVOLUME(1)
        write(*,'(3I3,12ES26.17)') il,k,idir,theta(1),vsh,SubsidCpMin(1), &
          SubsidCp(1),VlMpDyCp(1),VlMp,ArMpTp, &
          sqrt(1.d0-VlMp),ShrParA(il),ShrParB(il),ShrParC(il),ShrParD(il)
      enddo
    enddo
  enddo
end program
