program provider_driver75
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 implicit none
 integer,parameter::n=2
 type(b110_default_mvg_parameters_t),target::p,badp
 type(b110_default_mvg_provider_t)::parent
 type(frozen_liquid75_provider_t)::frozen,zero,bad
 real(real64)::coeff(24,n),ice(n),original_ice(n),head(n),previous(n),t(n),k(n),cap(n),dk(n), &
  ft(n),fk(n),fc(n),fd(n),zt(n),zk(n),zc(n),zd(n),old_t(n),old_k(n),old_c(n),old_d(n), &
  di(n),fdi(n),zdi(n),point,basepoint,inverse(n),omega,bad_dt,bad_omega,bad_ice(n)
 real(real64),allocatable::observed_ice(:),beta(:)
 integer::i,j,status,invalid=0,mask
 logical::ready,available,parent_available
 coeff=0
 do j=1,n
  coeff(1:7,j)=[.05d0,.45d0,1d0,.02d0,.5d0,1.5d0,1d0/3d0]
  coeff(8,j)=coeff(4,j);coeff(10,j)=coeff(3,j);coeff(11,j)=.999d0;coeff(12,j)=.99d0*coeff(3,j)
  coeff(22,j)=-1e6;coeff(23,j)=1e-12
 enddo
 call initialize_b110_default_mvg_parameters(p,coeff)
 call bind_b110_default_mvg_provider(parent,p,.006d0)
 ice=[0d0,.03d0];original_ice=ice
 call bind_frozen_liquid75(frozen,p,.006d0,ice,7d0,status);if(status/=FH75_OK)error stop 'frozen bind'
 call bind_frozen_liquid75(zero,p,.006d0,[0d0,0d0],7d0,status);if(status/=FH75_OK)error stop 'zero bind'
 ! The worker snapshot owns its ice copy. Neither the input nor a returned view can mutate it.
 ice=0
 call inspect_frozen_liquid75(frozen,ready,observed_ice,beta,omega)
 if(.not.ready.or.any(observed_ice/=original_ice).or.omega/=7)error stop 'immutable snapshot'
 observed_ice=0;beta=0
 call inspect_frozen_liquid75(frozen,ready,observed_ice,beta,omega)
 if(any(observed_ice/=original_ice).or.any(beta<=0))error stop 'mutated returned view'
 call bits('ICE',observed_ice);call bits('BETA',beta)
 call bits('MATERIAL',[coeff(1:7,1),.006d0,7d0])
 do i=1,5
  select case(i)
  case(1);head=[-100d0,-200d0]
  case(2);head=[-10d0,-20d0]
  case(3);head=[-1000d0,-5000d0]
  case(4);head=[-.01d0,-.02d0]
  case(5);head=[0d0,100d0]
  end select
  previous=[nearest(head(1),-1d0),nearest(head(2),-1d0)]
  call parent%evaluate(head,t,k,cap,dk);call parent%evaluate(previous,old_t,old_k,old_c,old_d)
  call frozen%evaluate(head,ft,fk,fc,fd);call zero%evaluate(head,zt,zk,zc,zd)
  if(any(zt/=t).or.any(zk/=k).or.any(zc/=cap).or.any(zd/=dk))error stop 'zero ice liquid law'
  if(any(fc/=cap).or.ft(1)/=t(1).or.fk(1)/=k(1).or.fd(1)/=dk(1))error stop 'unchanged liquid node'
  call parent%evaluate_water_content_increment(head,previous,t,old_t,di)
  call frozen%evaluate_water_content_increment(head,previous,ft,old_t+original_ice,fdi)
  call zero%evaluate_water_content_increment(head,previous,zt,old_t,zdi)
  if(any(di/=fdi).or.any(di/=zdi))error stop 'constant ice stable increment'
  write(*,'(a,1x,i0)')'CASE',i
  call bits('HEAD',head);call bits('LIQUID_THETA',t);call bits('LIQUID_K',k);call bits('LIQUID_CAP',cap);call bits('LIQUID_DK',dk)
  call bits('TOTAL_THETA',ft);call bits('FROZEN_K',fk);call bits('FROZEN_CAP',fc);call bits('FROZEN_DK',fd)
  call bits('ZERO_THETA',zt);call bits('ZERO_K',zk);call bits('ZERO_CAP',zc);call bits('ZERO_DK',zd)
  call bits('DELTA_LIQUID',di);call bits('DELTA_TOTAL',fdi)
  call bits('DELTA_ZERO',zdi)
  do j=1,n
   call parent%evaluate_point_conductivity(j,head(j),t(j),basepoint,parent_available)
   call frozen%evaluate_point_conductivity(j,head(j),ft(j),point,available)
   if(.not.available.or..not.parent_available)error stop 'point availability'
   if(abs(point-basepoint*beta(j))>16*spacing(max(abs(point),tiny(1d0))))error stop 'point liquid law'
   call bits('POINT', [real(j,real64),basepoint,point])
  enddo
  do mask=1,15
   call parent%evaluate_demand(head,mask,zt,zk,zc,zd)
   call frozen%evaluate_demand(head,mask,ft,fk,fc,fd)
   if(iand(mask,CONSTITUTIVE_DEMAND_WATER_CONTENT)/=0)then
    if(any(ft/=zt+original_ice))error stop 'demand storage'
   endif
   if(iand(mask,CONSTITUTIVE_DEMAND_CAPACITY)/=0)then
    if(any(fc/=zc))error stop 'demand capacity'
   endif
   if(iand(mask,CONSTITUTIVE_DEMAND_CONDUCTIVITY)/=0)then
    if(any(fk/=zk*beta))error stop 'demand conductivity'
   endif
   if(iand(mask,CONSTITUTIVE_DEMAND_DKDH)/=0)then
    if(any(fd/=zd*beta))error stop 'demand slope'
   endif
  enddo
  if(i<=3)then
   call invert_liquid_content75(p,.006d0,t,inverse,status);if(status/=FH75_OK)error stop 'inverse'
   call parent%evaluate(inverse,zt,zk,zc,zd)
   if(any(abs(real(zt,real128)-real(t,real128))>1e-16_real128))error stop 'inverse mass'
   call bits('INVERSE_HEAD',inverse);call bits('INVERSE_THETA',zt)
  endif
 enddo
 do i=1,10
  badp=p;bad_dt=.006d0;bad_omega=7;bad_ice=original_ice
  select case(i)
  case(1);bad_dt=0
  case(2);bad_omega=-1
  case(3);bad_omega=21
  case(4);bad_omega=ieee_value(0d0,ieee_quiet_nan)
  case(5);bad_ice(1)=-.01d0
  case(6);bad_ice(2)=.4d0
  case(7);bad_ice(1)=ieee_value(0d0,ieee_quiet_nan)
  case(8);badp%elastic_storage_active=.true.
  case(9);badp%ksatexm_extension_enabled=.true.
  case(10);badp%continuous_saturation_conductivity=.true.
  end select
  call bind_frozen_liquid75(bad,badp,bad_dt,bad_ice,bad_omega,status)
  if(status==FH75_OK)error stop 'unavailable binding accepted'
  invalid=invalid+1;write(*,'(a,2(1x,i0))')'BIND_REFUSAL',i,status
 enddo
 call invert_liquid_content75(p,.006d0,[.45d0,.45d0],inverse,status)
 if(status/=FH75_DOMAIN)error stop 'unidentified saturated head accepted'
 write(*,'(a,1x,i0)')'SATURATED_INVERSE_REFUSAL',status
 write(*,'(a,3(1x,i0))')'COUNTS',5,75,invalid
 write(*,'(a)')'FIXED_ICE_PROVIDER_SEAM_ONLY_NO_REFERENCE_OR_THERMAL_MODEL_STEPS'
contains
 subroutine bits(label,values)
  character(*),intent(in)::label
  real(real64),intent(in)::values(:)
  integer::i
  write(*,'(a)',advance='no')trim(label)
  do i=1,size(values)
   write(*,'(1x,z16.16)',advance='no')transfer(values(i),0_int64)
  enddo
  write(*,*)
 end subroutine
end program
