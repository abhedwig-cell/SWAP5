! Full unmodified original MACROSTATE call, two identical wet domains.
! swmbf=2 initializes the native local icgwl in domain 1 before domain 2.
program geometry_probe
  use MOD_macropore
  use MOD_grid, only: numnod,dz
  use variables, only: dt
  implicit none
  integer k
  real(8) expected
  ! Original output assignment copies to a fixed macp array without slicing.
  ! Pad the inactive grid to that declared length; only cell 1 stores water.
  numnod=macp
  dz=1.d0
  dt=.01d0
  NumDm=2
  IcTopMp=1
  ICpBtDm=1
  ICpBtDmM1=1
  ICpBtDmPot=1
  ICpTpSatZon=2
  swmbf=2
  swabs=1
  ZBtDm=-1.d0
  DiPoCp=10.d0
  PpDmCp=.5d0
  QExcMtxDmCp=0.d0
  QInTopLatDm=0.d0
  QInTopVrtDm=0.d0
  QOutDrRapCp=0.d0
  WaUnsat=0.d0
  expected=sqrt(.9d0)*.5d0*(4.d0/10.d0)*.1d0*(sqrt(1.01d0)-1.d0)
  do k=0,2
    VlMpStCp=0.d0
    VlMpStCp(1)=.05d0
    VlMpDyCp=0.d0
    VlMpDyCp(1)=.05d0
    VlMpDm=.05d0
    VlMpDmCp=0.d0
    VlMpDmCp(:,1)=.05d0
    VlMpDmCpM1=VlMpDmCp
    WaSrMpDm=.05d0
    WaUnMpDm=.05d0
    WaUnMpDmCp=0.d0
    WaUnMpDmCp(:,1)=.05d0
    WaUnMpDmCpM1=WaUnMpDmCp
    AwlCorFac=sqrt(.9d0)
    TimAbsCumDmCp=1.d0
    SorpDmCp=.1d0
    ThtSrpRefDmCp=.405d0
    FlEndSrpEvt=.false.
    if(k==1) FlEndSrpEvt(1,1)=.true.
    if(k==2) FlEndSrpEvt(2,1)=.true.
    call MACROSTATE()
    write(*,'(I2,8ES26.17)') k,ThtSrpRefDmCp(1,1),ThtSrpRefDmCp(2,1), &
      TimAbsCumDmCp(1,1),TimAbsCumDmCp(2,1),AwlCorFac(1), &
      WaUnMpDm(1)+WaUnMpDm(2),VlMpDm(1)+VlMpDm(2),expected
  enddo
  ! Closing pores are held open by existing water in original MPVOLUME(2).
  swmbf=1
  VlMpDm=.03d0
  VlMpDmCp(:,1)=.03d0
  VlMpDmCpM1(:,1)=.05d0
  WaSrMpDm=.04d0
  WaUnMpDm=.04d0
  call MPVOLUME(2)
  write(*,'(I2,8ES26.17)') 3,VlMpDm(1),VlMpDm(2), &
    WaSrMpDm(1),WaSrMpDm(2),VlMpDyCp(1),VlMpStCp(1),VlMp,0.d0
end program
