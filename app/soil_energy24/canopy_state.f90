! Finite warm interception-water state. Hydrologic storage remains original-owned.
module mod_canopy_state24
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::E24_STATE=2404
 real(real64),save::accepted_temperature=0d0,bounds(2)=0d0,accepted_stock=0d0
 real(real64),save::observed(8)=0d0
 logical,save::initialized=.false.,configured=.false.,stock_known=.false.,pending=.false.
 integer,save::sequence=0
 public::configure_state24,observe_inventory24,inventory24,commit_inventory24,checkpoint_state24
contains
 subroutine configure_state24(range,initial,status)
  real(real64),intent(in)::range(2),initial
  integer,intent(out)::status
  status=E24_STATE
  if(any(.not.ieee_is_finite(range)).or..not.ieee_is_finite(initial))return
  if(range(1)<0d0.or.range(2)<=range(1).or.initial<range(1).or.initial>range(2))return
  if(initialized)then
   if(accepted_temperature<range(1).or.accepted_temperature>range(2))return
  else
   accepted_temperature=initial;initialized=.true.
  endif
  bounds=range;configured=.true.;status=0
 end subroutine

 subroutine observe_inventory24(time,step,before,after,inflow,vapor,caploss,capacity,status)
  real(real64),intent(in)::time,step,before,after,inflow,vapor,caploss,capacity
  integer,intent(out)::status
  real(real64)::values(8)
  status=E24_STATE;values=[time,step,before,after,inflow,vapor,caploss,capacity]
  if(pending)return
  if(any(.not.ieee_is_finite(values)).or.step<=0d0)return
  if(any(values(3:8)<0d0).or.caploss/=0d0.or.before>capacity.or.after>capacity)return
  if(stock_known)then
   if(before/=accepted_stock)return
  endif
  ! Both stocks are actual observations. Never recover one by subtraction.
  observed=values;pending=.true.;sequence=sequence+1;status=0
 end subroutine

 subroutine inventory24(time,step,current_stock,water0,water1,temperature0,inflow,vapor,witness,status)
  real(real64),intent(in)::time,step,current_stock
  real(real64),intent(out)::water0,water1,temperature0,inflow,vapor
  integer,intent(out)::witness,status
  water0=0d0;water1=0d0;temperature0=0d0;inflow=0d0;vapor=0d0;witness=0;status=E24_STATE
  if(.not.pending.or..not.configured.or..not.initialized)return
  if(time/=observed(1).or.step/=observed(2).or.current_stock/=observed(4))return
  water0=observed(3);water1=observed(4);temperature0=accepted_temperature
  inflow=observed(5)*step;vapor=observed(6)*step;witness=sequence;status=0
 end subroutine

 subroutine commit_inventory24(time,step,temperature,status)
  real(real64),intent(in)::time,step,temperature
  integer,intent(out)::status
  status=E24_STATE
  if(.not.pending.or..not.configured.or..not.initialized)return
  if(time/=observed(1).or.step/=observed(2).or..not.ieee_is_finite(temperature))return
  if(temperature<bounds(1).or.temperature>bounds(2))return
  accepted_temperature=temperature;accepted_stock=observed(4);stock_known=.true.;pending=.false.;status=0
 end subroutine

 subroutine checkpoint_state24(unit,reading,status)
  integer,intent(in)::unit
  logical,intent(in)::reading
  integer,intent(out)::status
  real(real64)::candidate
  integer::ios
  status=E24_STATE
  if(pending)return
  if(reading)then
   candidate=0d0
   read(unit,iostat=ios)candidate
   if(ios/=0)return
   if(.not.ieee_is_finite(candidate))return
   if(candidate<0d0)return
   if(configured)then
    if(candidate<bounds(1).or.candidate>bounds(2))return
   endif
   accepted_temperature=candidate;initialized=.true.;stock_known=.false.;status=0
  else
   if(.not.initialized.or..not.configured)return
   write(unit,iostat=ios)accepted_temperature
   if(ios==0)status=0
  endif
 end subroutine
end module
