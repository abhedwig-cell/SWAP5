! Real ABSORPTION/SATFLOW interfaces; driver supplies the literal host K basis.
program lateral_basis
  use MOD_macropore
  use MOD_MvG, only:cofgen,watcon,hconduc
  use MOD_grid, only:numnod,layer,nod1lay,dz,z
  use variables, only:theta,thetas,thetar,h,k,dt
  implicit none
  interface
    subroutine science03_soil_init() bind(C)
    end subroutine
  end interface
  real(8) cp(madm,macp),pot(madm),incoming(macp),inp(madm),fraction,kh,sf,expected,qu,qs
  real(8) heads(4),fractions(3)
  integer i,j
  call science03_soil_init()
  nod1lay(1)=1
  thetas=.405d0;thetar=.055d0;h=-100d0
  SorpFacParl=.33d0
  call PARLANGE(1,1)
  numnod=3;layer=1;dz=1d0;z=-.5d0
  z(2)=-1.5d0;z(3)=-2.5d0
  dt=.01d0;NumDm=1;IcTopMp=2;ICpBtDm=2
  ICpTpWaSrDm=1;ICpBtPerZon=0;ICpTpPerZon=0
  swmbf=2;swabs=1;SwDarcy=1;FrReduQ=1d0
  ShapeFacMp=1.5d0;DiPoCp=10d0;PpDmCp=1d0;FrMpWalWet=1d0
  AwlCorFac=sqrt(.95d0);ZWaLevDm=-1d0;SwSep=1
  TimAbsCumDmCp=1d0;ThtSrpRefDmCp=.405d0
  SorpMax=0d0;SorpDmCp=0d0
  thetas=.405d0;thetar=.055d0
  heads=[-100d0,-20d0,-10.000001d0,-.000001d0]
  fractions=[1d0,.95d0,.8d0]
  do j=1,3
    fraction=fractions(j);FrArMtrx=fraction
    do i=1,4
      h=heads(i);theta=watcon(1,h(2));kh=hconduc(1,h(2),theta(2),10d0)
      ! Literal SOILWATER post-retention assignment. The real ABSORPTION body
      ! below consumes it; this driver does not claim to call SOILWATER.
      k=fraction*kh
      ICpTpSatZon=3
      call ABSORPTION(1,1,cp,pot)
      qu=cp(1,2)/dt
      sf=.33d0+.67d0*(1d0-((.405d0-theta(2))/.35d0)**SorpAlfa(1))
      expected=8d0*1.5d0*kh*sf*(.5d0-h(2))/100d0
      write(*,'(A,8ES26.17)') 'U',fraction,h(2),theta(2),kh,sf,qu,expected,qu/expected
    enddo
    h=0d0;theta=.405d0
    ! Literal MACROINI CDarcy definition; SATFLOW itself is called unchanged.
    CDarcy=8d0*1.5d0*cofgen(3,1)/100d0
    call SATFLOW(0,1,2,2,0d0,2,1d0,-1d0,incoming,inp,cp,pot)
    call SATFLOW(1,1,2,2,0d0,2,1d0,-1d0,incoming,inp,cp,pot)
    call SATFLOW(2,1,2,2,0d0,2,1d0,-1d0,incoming,inp,cp,pot)
    qs=cp(1,2)/dt
    expected=8d0*1.5d0*cofgen(3,1)*.5d0/100d0
    write(*,'(A,4ES26.17)') 'S',fraction,qs,expected,qs/expected
  enddo
end program
