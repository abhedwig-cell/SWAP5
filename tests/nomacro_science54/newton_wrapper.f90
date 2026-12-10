! Qualification-only manufactured context at the first original HeadCalc call.
subroutine science54_headcalc() bind(C,name='__wrap_headcalc_')
 use MOD_grid,only:numnod,dz,zbotcp
 use MOD_swap_base,only:swmacro,swfrost
 use variables,only:h,theta,gwl,pond,qbot,swbotb,swkimpl,maxit,fldtmin,fldecdt,dt,numbit
 use MOD_MvG,only:watcon
 use plant_interface,only:sw_drought,fl_cropemergence,sw_oxygen,swwrtnonox,noddrz,hlim3l,hlim3h,hlim4,rd
 use MOD_meteo,only:ptra
 use MOD_cropdevelopment,only:lrv_node
 use MOD_cropdevelopment,only:adcrh,adcrl,sw_salinity,sw_compensate,swdmi2rd,cumdens_top
 use MOD_drain,only:qdra
 use MOD_irrigation,only:qssdi
 use MOD_rootextraction,only:RootExtraction
 use MOD_SoilWater,only:SoilWaterStateVar
 implicit none
 interface
  subroutine original_headcalc() bind(C,name='__real_headcalc_')
  end subroutine
 end interface
 integer::i,u
 if(swmacro/=0.or.swbotb/=6.or.numnod<2.or.swfrost/=0)error stop 541
 swkimpl=1;maxit=1;fldtmin=.false.;dt=.01d0
 if(sw_drought/=3.or.sw_oxygen/=2)error stop 543
 fl_cropemergence=.true.;swwrtnonox=0
 lrv_node(1:2)=.01d0
 noddrz=2;rd=abs(zbotcp(2));ptra=.1d0
 hlim3l=-800;hlim3h=-200;hlim4=-8000;adcrh=.5d0;adcrl=.1d0
 sw_salinity=0;sw_compensate=0;swdmi2rd=0;cumdens_top(1:3)=[0d0,.5d0,1d0]
 h(1:numnod)=-4400
 do i=1,numnod
  theta(i)=watcon(i,h(i))
 enddo
 gwl=999;pond=0;qbot=0;qdra=0;qssdi=0
 call RootExtraction(2)
 call SoilWaterStateVar(1)
 call science54_record('accepted-origin.bin')
 call original_headcalc()
 if(.not.fldecdt)error stop 542
 call science54_record('original-refusal.bin')
 call SoilWaterStateVar(2)
 call science54_record('caller-restored.bin')
 call RootExtraction(2)
 call science54_record('root-revalidated.bin')
 open(newunit=u,file='actual-refusal.txt',status='new',action='write')
 write(u,*)fldecdt,numbit,dt,maxit
 close(u)
 stop 0
end subroutine

subroutine science54_record(name)
 use iso_fortran_env,only:int64
 use MOD_grid,only:numnod
 use variables,only:h,theta,gwl,pond
 use variables,only:qrot
 use MOD_re_global,only:qpotrot,qredwet,qreddry,qredsol,qredfrs,qredrwu,hroot,mroot,mflux, &
  qrosum,qredwetsum,qreddrysum,qredsolsum,qredfrssum,alpwetnoddrz,alpdrynodrtz
 use MOD_re_global,only:alpwet,alpdry,alpsol,alpfrs,alptot
 use MOD_RWU_micro,only:PP,PL,UpwPot
 use O2_pars,only:c_top
 implicit none
 character(len=*),intent(in)::name
 integer::u
 open(newunit=u,file=name,access='stream',form='unformatted',status='new',action='write')
 write(u)int(numnod,int64)
 write(u)h(1:numnod),theta(1:numnod),gwl,pond
 write(u)qrot(1:numnod),qpotrot(1:numnod),qredrwu(1:numnod),hroot(1:numnod),mroot(1:numnod),mflux(1:numnod)
 write(u)alpwet(1:numnod),alpdry(1:numnod),alpsol(1:numnod),alpfrs(1:numnod),alptot(1:numnod),UpwPot(1:numnod)
 write(u)qrosum,qredwetsum,qreddrysum,qredsolsum,qredfrssum,alpwetnoddrz,alpdrynodrtz
 write(u)PP,PL,c_top(1:3)
 close(u)
end subroutine
