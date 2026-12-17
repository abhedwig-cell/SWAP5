! Independent authenticated B1.11 routines own every biological calculation.
program biology14_source_donor
 use iso_fortran_env,only:int64,real64
 use b111_oracle
 use atmosphere_interface,only:tav,rad
 use plant_interface,only:dvs,tsum,kdif,fl_start_cropemergence
 use MOD_meteo,only:tmn,tavd,lat
 use variables,only:daynr
 implicit none
 integer(int64)::header14(4)
 real(real64)::v14(29),tmax14,iqrot_day,iptra_day,reltr
 integer::input14,output14,param14,day14,last14,harvest14,rotation14,final14,crop14,st14
 logical::active14
 character(2048)::path14
 call get_command_argument(1,path14);open(newunit=param14,file=trim(path14),access='stream',form='unformatted',status='old')
 read(param14)header14,v14
 if(header14(1)/=51401.or.header14(3)/=1.or.header14(4)/=12)error stop 'independent donor parameter frame'
 p_wof%idsl=int(v14(1));p_wof%dlo=v14(2);p_wof%dlc=v14(3);p_wof%tsumea=v14(4);p_wof%tsumam=v14(5);kdif=v14(6)
 p%eff=v14(7);p%cfrdm=v14(8);p%relmf=v14(9);p%cvr=v14(10);p%cvs=v14(11);p%cvl=v14(12);p%cvo=v14(13)
 p%q10=v14(14);p%rmr=v14(15);p%rml=v14(16);p%rms=v14(17);p%tbase=v14(18);p%rmo=v14(19);p%perdl=v14(20);p%rgrlai=v14(21)
 p%tdwi=v14(22);p%span=v14(23);p%ssa=v14(24);p%spa=v14(25);p%dvsend=2d0;p%sw_potrelmf=1
 call table14(p_wof%dtsmtb);call table14(p%amaxtb);call table14(p%tmpftb);call table14(p%tmnftb);call table14(p%rfsetb)
 call table14(p%frtb);call table14(p%fltb);call table14(p%fstb);call table14(p%fotb);call table14(p%rdrrtb);call table14(p%rdrstb);call table14(p%slatb)
 close(param14)
 call get_command_argument(2,path14);open(newunit=input14,file=trim(path14),status='old')
 read(input14,*)last14,harvest14,rotation14,final14
 call get_command_argument(3,path14);open(newunit=output14,file=trim(path14),access='stream',form='unformatted',status='new')
 sw_wofost=1;crop14=1;active14=.true.;fl_start_cropemergence=.true.;r_act%glaiex=0d0;m_act%tdelay=0
 s_act%fl_potential=.false.;call initialize_wofost(s_act);call emit14(0)
 do day14=1,last14
  read(input14,*,iostat=st14)daynr,tmn,tmax14,rad,lat,iqrot_day,iptra_day
  if(st14/=0)error stop 'complete independent donor source weather and accepted water'
  if(active14)then
   tav=(tmn+tmax14)*.5d0;tavd=(tmax14+tav)*.5d0;s_pot=s_act;s_pot%fl_potential=.true.
   call assimilation();call update_dvs_rate()
   ! Literal source water-stress branch, nihil=1d-10 from authenticated params.f90.
   if(dabs(iptra_day)<1d-10)then
    reltr=1d0
   else
    reltr=max(0d0,min(1d0,iqrot_day/iptra_day))
   endif
   call update_wofost(s_act,r_act,m_act,reltr)
   if(dvs>=2d0)active14=.false.
  endif
  if(day14==harvest14.or.day14==final14)active14=.false.
  if(day14==rotation14)then
   crop14=2;active14=.true.;r_act%glaiex=0d0;call initialize_wofost(s_act)
  endif
  call emit14(day14)
 enddo
 close(input14);close(output14)
contains
 subroutine table14(table)
  real(real64),intent(out)::table(:)
  integer(int64)::n14
  real(real64),allocatable::x14(:),y14(:)
  integer::i14
  read(param14)n14
  if(n14<1.or.2*n14>size(table))error stop 'bounded complete donor table'
  allocate(x14(n14),y14(n14));read(param14)x14,y14;table=0d0
  do i14=1,int(n14)
   table(2*i14-1)=x14(i14);table(2*i14)=y14(i14)
  enddo
 end subroutine
 subroutine emit14(day)
  integer,intent(in)::day
  write(output14)int(day,int64),int(crop14,int64),merge(1_int64,0_int64,active14), &
   dvs,tsum,s_act%wrt,s_act%wst,s_act%wso,s_act%laiexp,s_act%dwrt,s_act%dwst,s_act%dwlv,s_act%lai,s_act%wlv
  write(output14)int(s_act%ilv,int64),int(nofd,int64),merge(1_int64,0_int64,fl_anthesis), &
   s_act%lv(:s_act%ilv),s_act%sla(:s_act%ilv),s_act%lvage(:s_act%ilv),atmin7
 end subroutine
end program
