subroutine capacity_observer(task) bind(C,name="__wrap___mod_top_MOD_boundtop")
 use iso_c_binding,only:c_int
 use MOD_top,only:observe_original_evaporation_capacity,q0,hsurf,ftoph,FlRunoff
 use MOD_grid,only:numnod
 use MOD_meteo,only:empreva,peva
 use variables,only:h,k,reva,epd,pond,runots
 implicit none
 integer(c_int),intent(in)::task
 interface
  subroutine original_boundtop(task) bind(C,name="__real___mod_top_MOD_boundtop")
   import c_int
   integer(c_int),intent(in)::task
  end subroutine
 end interface
 real(8)::capacity,again,values(8),saved_h(numnod),saved_k(numnod),saved_emp,saved_peva
 logical::flags(2)
 integer::status
 integer,save::calls=0,not_demand_limited=0
 real(8),save::max_violation=0d0,max_capacity=0d0
 call original_boundtop(task)
 if(task/=2)return
 saved_h=h(1:numnod);saved_k=k(1:numnod)
 values=[q0,hsurf,reva,epd,pond,runots,empreva,peva];flags=[ftoph,FlRunoff]
 call observe_original_evaporation_capacity(capacity,status)
 if(status/=0)error stop 'native capacity unavailable'
 if(any(saved_h/=h(1:numnod)).or.any(saved_k/=k(1:numnod)))error stop 'capacity changed native profile'
 if(any(values/=[q0,hsurf,reva,epd,pond,runots,empreva,peva]).or.any(flags.neqv.[ftoph,FlRunoff])) &
  error stop 'capacity changed native boundary'
 if(reva>capacity+1d-12)error stop 'native vapor exceeds native Darcy envelope'
 ! The capacity must not become the preceding actual/potential demand.
 saved_emp=empreva;saved_peva=peva
 empreva=0;peva=0
 call observe_original_evaporation_capacity(again,status)
 empreva=saved_emp;peva=saved_peva
 if(status/=0.or.again/=capacity)error stop 'capacity depends on previous demand'
 if(capacity>max(0d0,reva)+1d-8)not_demand_limited=not_demand_limited+1
 max_violation=max(max_violation,reva-capacity);max_capacity=max(max_capacity,capacity)
 calls=calls+1
 if(calls==1.or.mod(calls,1000)==0)then
  open(988,file='capacity_observer.txt',status='replace')
  write(988,*)calls,not_demand_limited,max_violation,max_capacity
  close(988)
 endif
end subroutine
