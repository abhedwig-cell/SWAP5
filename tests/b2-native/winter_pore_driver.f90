program winter_pore_driver
 use iso_fortran_env,only:real64
 use mod_b110_default_mvg_provider
 use mod_frozen_liquid_hydraulics75
 use mod_b2_frozen_pore_hydraulics
 implicit none
 type(b110_default_mvg_parameters_t),target::hp
 type(frozen_liquid75_provider_t)::old
 type(b2_frozen_pore_provider_t)::pore
 real(real64)::cof(24,2),ice(2),h(2),w(2),k(2),c(2),dk(2),wo(2),ko(2),co(2),dko(2),inc(2),left(2)
 real(real64),allocatable::cap(:)
 integer::i,status
 logical::ready
 cof=0
 do i=1,2
  cof(1,i)=.032d0;cof(2,i)=.423d0;cof(3,i)=4.75d0;cof(4,i)=.0135d0
  cof(5,i)=.365d0;cof(6,i)=1.455d0;cof(7,i)=1-1/cof(6,i);cof(8,i)=cof(4,i)
  cof(10,i)=cof(3,i);cof(11,i)=.999d0;cof(12,i)=.99d0*cof(3,i);cof(22,i)=-1d6;cof(23,i)=1d-12
 enddo
 call initialize_b110_default_mvg_parameters(hp,cof)
 ice=[.1d0,.2d0]
 call bind_b2_frozen_pore(pore,hp,1d0/96,ice,2d0,status)
 if(status/=0)stop 10
 call inspect_b2_frozen_pore(pore,ready,cap)
 if(.not.ready.or.any(cap>=0))stop 11
 call bind_frozen_liquid75(old,hp,1d0/96,ice,2d0,status)
 if(status/=FH75_OK)stop 12
 h=cap-100
 call old%evaluate(h,wo,ko,co,dko)
 call pore%evaluate(h,w,k,c,dk)
 if(any(w/=wo).or.any(k/=ko).or.any(c/=co).or.any(dk/=dko))stop 13
 left=w
 h=cap+1
 call pore%evaluate(h,w,k,c,dk)
 if(any(w/=hp%cofgen(2,:)).or.any(c/=0).or.any(dk/=0))stop 14
 call pore%evaluate_water_content_increment(h,cap-100,w,left,inc)
 if(any(inc/=w-left))stop 15
 ko=k
 h=100
 call pore%evaluate(h,w,k,c,dk)
 if(any(w/=hp%cofgen(2,:)).or.any(k/=ko).or.any(c/=0).or.any(dk/=0))stop 16
 call old%evaluate(h,wo,ko,co,dko)
 if(any(wo<=hp%cofgen(2,:)))stop 17 ! Negative control exposes original unsaturated domain.
 h=cap-.0001d0
 call pore%evaluate(h,w,k,c,dk)
 if(any(w>hp%cofgen(2,:)).or.maxval(abs(w-hp%cofgen(2,:)))>1d-5)stop 18
 call bind_b2_frozen_pore(pore,hp,1d0/96,[.5d0,.2d0],2d0,status)
 if(status==0)stop 19
 print *,'B2_NATIVE_FROZEN_PORE_CAP=PASS',cap,inc
end program
