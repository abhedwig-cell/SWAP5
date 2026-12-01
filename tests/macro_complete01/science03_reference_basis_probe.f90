! Full original PARLANGE, ABSORPTION, MACROSTATE and WATSTOR interfaces.
program reference_basis
  use MOD_macropore
  use MOD_MvG, only: cofgen
  use MOD_grid, only: numnod,layer,nod1lay,dz
  use variables, only: theta,thetas,thetar,h,dt,volact
  implicit none
  interface
    subroutine science03_soil_init() bind(C)
    end subroutine
  end interface
  real(8) cp(madm,macp),pot(madm),before,after,increment,fraction,cap
  integer i,j
  call science03_soil_init()
  do i=1,8
    nod1lay(i)=i
    thetas(i)=cofgen(2,i)
    thetar(i)=cofgen(1,i)
    h(i)=-100.d0
    SorpFacParl(i)=.5d0
    if(i<=3)SorpFacParl(i)=.33d0
    call PARLANGE(1,i)
    write(*,'(A,I3,3ES26.17)') 'P',i,SorpMax(i),SorpAlfa(i),SorpFacParl(i)
  enddo
  numnod=macp
  layer=1
  dz=1.d0
  dt=.01d0
  NumDm=2
  IcTopMp=1
  ICpBtDm=1
  ICpBtDmM1=1
  ICpBtDmPot=1
  ICpTpSatZon=2
  ICpBtPerZon=0
  ICpTpPerZon=0
  ICpTpWaSrDm=1
  swmbf=2
  swabs=1
  SwDarcy=0
  FrReduQ=1.d0
  ZBtDm=-1.d0
  DiPoCp=10.d0
  PpDmCp=.5d0
  QInTopLatDm=0.d0
  QInTopVrtDm=0.d0
  QOutDrRapCp=0.d0
  WaUnsat=0.d0
  SorpMax=.1d0
  SorpAlfa=0.d0
  thetas=.405d0
  thetar=.055d0
  h=-100.d0
  cap=.25d0
  do j=1,3
    fraction=1.d0
    if(j==2)fraction=.95d0
    if(j==3)fraction=.8d0
    FrArMtrx=fraction
    theta=0.d0
    theta(1)=.3d0
    call WATSTOR()
    before=volact
    VlMpStCp=0.d0
    VlMpStCp(1)=1.d0-fraction
    VlMpDyCp=0.d0
    VlMpDyCp(1)=cap-VlMpStCp(1)
    VlMpDm=cap/2
    VlMpDmCp=0.d0
    VlMpDmCp(:,1)=cap/2
    VlMpDmCpM1=VlMpDmCp
    WaSrMpDm=cap/2
    WaUnMpDm=cap/2
    WaUnMpDmCp=VlMpDmCp
    WaUnMpDmCpM1=WaUnMpDmCp
    AwlCorFac=sqrt(1.d0-cap)
    FrMpWalWet=1.d0
    TimAbsCumDmCp=1.d0
    SorpDmCp=.1d0
    ThtSrpRefDmCp=.405d0
    QExcMtxDmCp=0.d0
    do i=1,2
      call ABSORPTION(1,i,cp,pot)
      ! ABSORPTION returns a step amount; the MACRORATE host divides by dt.
      QExcMtxDmCp(i,1)=cp(i,1)/dt
    enddo
    increment=sum(QExcMtxDmCp(1:2,1))*dt
    ! Exact host conservation update; no changing retention function is assumed.
    theta(1)=theta(1)+increment/fraction
    call WATSTOR()
    after=volact
    ! MB kinematic water is already updated by its upstream owner. Domain2
    ! is updated inside MACROSTATE. Close capacity to the new stored water,
    ! so both contacts stay fully wet and no end-contact weight confounds basis.
    WaUnMpDmCp(1,1)=cap/2-QExcMtxDmCp(1,1)*dt
    VlMpDmCp(:,1)=cap/2-QExcMtxDmCp(:,1)*dt
    VlMpDm(1:2)=VlMpDmCp(1:2,1)
    call MACROSTATE()
    write(*,'(A,I3,10ES26.17)') 'B',j,fraction,increment,after-before, &
      theta(1)-.3d0,sum(ThtSrpRefDmCp(1:2,1)-.405d0), &
      FrMpWalWet(1,1),FrMpWalWet(2,1),WaUnMpDm(1)+WaUnMpDm(2), &
      TimAbsCumDmCp(1,1),TimAbsCumDmCp(2,1)
  enddo
end program
