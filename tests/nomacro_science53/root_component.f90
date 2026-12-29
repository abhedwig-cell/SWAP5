! Manufactured direct original component probe; no Newton or model-day claim.
program original_root_ownership53
 use iso_fortran_env,only:int64
 use MOD_grid,only:numnod,dz,z,zbotcp
 use MOD_swap_base,only:swmacro,swfrost
 use variables,only:h,theta,gwl,pond,k,kmean,qrot,swbotb
 use plant_interface,only:sw_drought,fl_cropemergence,sw_oxygen,swwrtnonox,noddrz,hlim3l,hlim3h,hlim4,rd
 use MOD_meteo,only:ptra
 use MOD_cropdevelopment,only:adcrh,adcrl,sw_salinity,sw_compensate,swdmi2rd,cumdens_top
 use MOD_re_global,only:qpotrot,qrosum,qredwetsum,qreddrysum,qredsolsum,qredfrssum, &
  qredwet,qreddry,qredsol,qredfrs,alpwetnoddrz,alpdrynodrtz
 use MOD_rootextraction,only:RootExtraction
 use MOD_SoilWater,only:SoilWaterStateVar
 implicit none
 integer::u
 numnod=2;dz(1:2)=10;z(1:2)=[-5d0,-15d0];zbotcp(1:2)=[-10d0,-20d0]
 swmacro=0;swfrost=0;swbotb=6
 sw_drought=1;fl_cropemergence=.true.;sw_oxygen=0;swwrtnonox=0
 noddrz=2;rd=20;ptra=.1d0;hlim3l=-800;hlim3h=-200;hlim4=-8000
 adcrh=.5d0;adcrl=.1d0;sw_salinity=0;sw_compensate=0;swdmi2rd=0
 cumdens_top(1:3)=[0d0,.5d0,1d0]
 h(1:2)=-100;theta(1:2)=.3d0;gwl=-200;pond=0;k(1:2)=1;kmean(1:3)=1
 open(newunit=u,file='root-ownership.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)2_int64,4_int64
 call RootExtraction(2)
 call record()
 call SoilWaterStateVar(1)
 h(1:2)=-4400;theta(1:2)=.2d0;gwl=-210;pond=.1d0
 call RootExtraction(2)
 call record()
 call SoilWaterStateVar(2)
 call record()
 call RootExtraction(2)
 call record()
 close(u)
contains
 subroutine record()
  write(u)h(1:2),theta(1:2),gwl,pond
  write(u)qrot(1:2),qpotrot(1:2),qredwet(1:2),qreddry(1:2),qredsol(1:2),qredfrs(1:2)
  write(u)qrosum,qredwetsum,qreddrysum,qredsolsum,qredfrssum,alpwetnoddrz,alpdrynodrtz
 end subroutine
end program
