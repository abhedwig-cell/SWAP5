! Finite warm interception-water state. Hydrologic storage remains original-owned.
module mod_canopy_state24
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::E24_STATE=2404
 real(real64),save::accepted_temperature=0d0,bounds(2)=0d0,accepted_stock=0d0
 real(real64),save::observed(8)=0d0
 logical,save::initialized=.false.,configured=.false.,stock_known=.false.,pending=.false.
 integer,save::sequence=0
 public::configure_state24,observe_inventory24,inventory24,commit_inventory24,checkpoint_state24

 integer,parameter,public::E26_EXPORT=2605,EXPORT26_LIQUID=1,EXPORT26_CAPACITY=1,EXPORT26_HARVEST=2
 type,public::canopy_export26_trial
  integer::kind=0,policy=0,generation=-1,heat_sequence=-1,epoch=-1
  real(real64)::time=0d0,stock0=0d0,stock_seen=0d0,loss=0d0,temperature=0d0,heat=0d0
  logical::delayed=.false.
 end type
 integer,save::export_policy26=0,export_generation26=0,export_epoch26=0
 logical,save::export_pending26=.false.
 type(canopy_export26_trial),save::staged_export26=canopy_export26_trial()
 public::configure_export26,bind_export_stock26,prepare_export26,commit_export26,stage_export26,finish_export26,snapshot_export26
 public::configure_export_model26,bind_native_export26,validate_export_stock26,peek_export26
contains
 subroutine configure_state24(range,initial,status)
  real(real64),intent(in)::range(2),initial
  integer,intent(out)::status
  status=E24_STATE
  if(export_pending26)return
  if(any(.not.ieee_is_finite(range)).or..not.ieee_is_finite(initial))return
  if(range(1)<0d0.or.range(2)<=range(1).or.initial<range(1).or.initial>range(2))return
  if(initialized)then
   if(accepted_temperature<range(1).or.accepted_temperature>range(2))return
  else
   accepted_temperature=initial;initialized=.true.
  endif
  if(.not.configured.or.any(bounds/=range))export_epoch26=export_epoch26+1
  bounds=range;configured=.true.;status=0
 end subroutine

 subroutine observe_inventory24(time,step,before,after,inflow,vapor,caploss,capacity,status)
  real(real64),intent(in)::time,step,before,after,inflow,vapor,caploss,capacity
  integer,intent(out)::status
  real(real64)::values(8)
  status=E24_STATE;values=[time,step,before,after,inflow,vapor,caploss,capacity]
  if(export_pending26)return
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
  if(export_pending26)return
  if(.not.pending.or..not.configured.or..not.initialized)return
  if(time/=observed(1).or.step/=observed(2).or.current_stock/=observed(4))return
  water0=observed(3);water1=observed(4);temperature0=accepted_temperature
  inflow=observed(5)*step;vapor=observed(6)*step;witness=sequence;status=0
 end subroutine

 subroutine commit_inventory24(time,step,temperature,status)
  real(real64),intent(in)::time,step,temperature
  integer,intent(out)::status
  status=E24_STATE
  if(export_pending26)return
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
  if(export_pending26)return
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
   export_epoch26=export_epoch26+1
  else
   if(.not.initialized.or..not.configured)return
   write(unit,iostat=ios)accepted_temperature
   if(ios==0)status=0
  endif
 end subroutine
 ! New named LIQUID_EXPORT event APIs. Original hydrologic state is read-only.
 subroutine configure_export_model26(range,initial,policy,status)
  real(real64),intent(in)::range(2),initial
  integer,intent(in)::policy
  integer,intent(out)::status
  integer::st
  status=E26_EXPORT
  if(pending.or.export_pending26.or.policy/=EXPORT26_LIQUID)return
  if(any(.not.ieee_is_finite(range)).or..not.ieee_is_finite(initial))return
  if(range(1)<0d0.or.range(2)<=range(1).or.initial<range(1).or.initial>range(2))return
  if(initialized)then
   if(.not.ieee_is_finite(accepted_temperature))return
   if(accepted_temperature<range(1).or.accepted_temperature>range(2))return
  endif
  ! Validate both operations before either changes the accepted configuration.
  call configure_export26(policy,st)
  if(st/=0)error stop 'Inconsistent validated event-policy configuration'
  call configure_state24(range,initial,st)
  if(st/=0)error stop 'Inconsistent validated event-caloric configuration'
  status=0
 end subroutine

 subroutine bind_native_export26(stock,status)
  real(real64),intent(in)::stock
  integer,intent(out)::status
  status=E26_EXPORT
  if(.not.initialized.or..not.configured.or.pending.or.export_pending26)return
  if(export_policy26/=EXPORT26_LIQUID.or..not.ieee_is_finite(stock))return
  if(stock<0d0)return
  if(stock_known)then
   if(stock/=accepted_stock)return
  else
   ! Native stock is observed immediately after original restoration, before
   ! a crop update can hide a loss. Its hydrologic capacity is restored by its
   ! own original owner; no fabricated capacity is passed to the heat state.
   accepted_stock=stock;stock_known=.true.;export_epoch26=export_epoch26+1
  endif
  status=0
 end subroutine

 subroutine validate_export_stock26(stock,status)
  real(real64),intent(in)::stock
  integer,intent(out)::status
  status=E26_EXPORT
  if(.not.initialized.or..not.configured.or..not.stock_known.or.pending.or.export_pending26)return
  if(export_policy26/=EXPORT26_LIQUID.or..not.ieee_is_finite(stock))return
  if(stock/=accepted_stock)return
  status=0
 end subroutine

 subroutine peek_export26(trial,has_pending,status)
  type(canopy_export26_trial),intent(inout)::trial
  logical,intent(out)::has_pending
  integer,intent(out)::status
  has_pending=export_pending26;status=0
  if(.not.has_pending)return
  status=E26_EXPORT
  if(.not.valid_export26(staged_export26,.true.))return
  trial=staged_export26;status=0
 end subroutine

 subroutine configure_export26(policy,status)
  integer,intent(in)::policy
  integer,intent(out)::status
  status=E26_EXPORT
  if(pending.or.export_pending26.or.policy/=EXPORT26_LIQUID)return
  if(export_policy26/=policy)export_epoch26=export_epoch26+1
  export_policy26=policy;status=0
 end subroutine

 subroutine bind_export_stock26(stock,capacity,status)
  real(real64),intent(in)::stock,capacity
  integer,intent(out)::status
  status=E26_EXPORT
  if(.not.initialized.or..not.configured.or.pending.or.export_pending26)return
  if(export_policy26/=EXPORT26_LIQUID)return
  if(any(.not.ieee_is_finite([stock,capacity])))return
  if(stock<0d0.or.capacity<stock)return
  if(stock_known)then
   if(stock/=accepted_stock)return
  else
   ! An explicit observation after original initialization/native restoration;
   ! never a way to overwrite an already owned, changed physical stock.
   accepted_stock=stock;stock_known=.true.;export_epoch26=export_epoch26+1
  endif
  status=0
 end subroutine

 logical function mass_export26(before,after,loss)result(ok)
  real(real64),intent(in)::before,after,loss
  real(real128)::a,b,c,scale
  a=real(before,real128);b=real(after,real128);c=real(loss,real128)
  scale=abs(a)+abs(b)+abs(c)
  ok=abs(a-b-c)<=min(1e-10_real128,128*real(epsilon(1d0),real128)*scale)
 end function

 logical function heat_export26(before,after,loss,temperature,heat)result(ok)
  real(real64),intent(in)::before,after,loss,temperature,heat
  real(real128)::a,b,t,cl,external,residual
  a=real(before,real128);b=real(after,real128);t=real(temperature,real128)
  cl=real(4.18d0,real128)
  ! External heat is specified by the declared material path and loss volume.
  ! Never replace it with a closing residual computed from the stocks.
  external=cl*real(loss,real128)*t
  residual=cl*(b*t-a*t)+real(heat,real128)
  ok=abs(real(heat,real128)-external)<=128*real(epsilon(1d0),real128)*max(1.0_real128,abs(external))
  ok=ok.and.abs(residual)<=1e-9_real128
 end function

 logical function valid_export26(trial,allow_pending)result(ok)
  type(canopy_export26_trial),intent(in)::trial
  logical,intent(in)::allow_pending
  real(real64)::final_stock,expected_heat
  real(real128)::q
  ok=.false.
  if(.not.initialized.or..not.configured.or..not.stock_known.or.pending)return
  if(export_pending26.neqv.allow_pending)return
  if(export_policy26/=EXPORT26_LIQUID.or.trial%policy/=EXPORT26_LIQUID)return
  if(trial%generation/=export_generation26.or.trial%heat_sequence/=sequence.or.trial%epoch/=export_epoch26)return
  if(any(.not.ieee_is_finite([trial%time,trial%stock0,trial%stock_seen,trial%loss,trial%temperature,trial%heat])))return
  if(any(.not.ieee_is_finite([accepted_stock,accepted_temperature])))return
  if(trial%stock0/=accepted_stock.or.trial%temperature/=accepted_temperature)return
  if(trial%stock0<0d0.or.trial%loss<0d0.or.trial%stock_seen<0d0.or.trial%stock_seen>trial%stock0)return
  if(trial%temperature<bounds(1).or.trial%temperature>bounds(2))return
  select case(trial%kind)
  case(EXPORT26_CAPACITY)
   if(trial%delayed)return
   final_stock=trial%stock_seen
  case(EXPORT26_HARVEST)
   if(trial%delayed.neqv.(trial%loss>0d0))return
   ! Zero is a contract target for harvest, not a fabricated observation.
   ! A positive harvest event remains pending until reset supplies actual zero.
   final_stock=0d0
  case default
   return
  end select
  if(.not.mass_export26(trial%stock0,final_stock,trial%loss))return
  if(trial%loss==0d0.and.final_stock/=trial%stock0)return
  q=real(4.18d0,real128)*real(trial%loss,real128)*real(trial%temperature,real128)
  if(.not.ieee_is_finite(q).or.abs(q)>real(huge(1d0),real128))return
  expected_heat=real(q,real64)
  if(trial%heat/=expected_heat)return
  if(.not.heat_export26(trial%stock0,final_stock,trial%loss,trial%temperature,trial%heat))return
  ok=.true.
 end function

 subroutine prepare_export26(time,kind,loss,current_stock,trial,status)
  real(real64),intent(in)::time,loss,current_stock
  integer,intent(in)::kind
  type(canopy_export26_trial),intent(inout)::trial
  integer,intent(out)::status
  type(canopy_export26_trial)::candidate
  real(real128)::q
  status=E26_EXPORT
  if(any(.not.ieee_is_finite([time,loss,current_stock,accepted_temperature])))return
  if(loss<0d0)return
  q=real(4.18d0,real128)*real(loss,real128)*real(accepted_temperature,real128)
  if(.not.ieee_is_finite(q).or.abs(q)>real(huge(1d0),real128))return
  candidate%kind=kind;candidate%policy=export_policy26
  candidate%generation=export_generation26;candidate%heat_sequence=sequence;candidate%epoch=export_epoch26
  candidate%time=time;candidate%stock0=accepted_stock;candidate%stock_seen=current_stock
  candidate%loss=loss;candidate%temperature=accepted_temperature;candidate%heat=real(q,real64)
  candidate%delayed=kind==EXPORT26_HARVEST.and.loss>0d0
  if(.not.valid_export26(candidate,.false.))return
  trial=candidate;status=0
 end subroutine

 subroutine commit_export26(trial,actual_stock,status)
  type(canopy_export26_trial),intent(in)::trial
  real(real64),intent(in)::actual_stock
  integer,intent(out)::status
  status=E26_EXPORT
  if(.not.valid_export26(trial,.false.).or.trial%delayed)return
  if(.not.ieee_is_finite(actual_stock))return
  if(actual_stock/=trial%stock_seen)return
  if(.not.mass_export26(trial%stock0,actual_stock,trial%loss))return
  if(.not.heat_export26(trial%stock0,actual_stock,trial%loss,trial%temperature,trial%heat))return
  if(trial%loss>0d0)then
   accepted_stock=actual_stock;export_generation26=export_generation26+1
  endif
  status=0
 end subroutine

 subroutine stage_export26(trial,status)
  type(canopy_export26_trial),intent(in)::trial
  integer,intent(out)::status
  status=E26_EXPORT
  if(.not.valid_export26(trial,.false.))return
  if(trial%kind/=EXPORT26_HARVEST.or..not.trial%delayed)return
  staged_export26=trial;export_pending26=.true.;status=0
 end subroutine

 subroutine finish_export26(time,actual_stock,completed,status)
  real(real64),intent(in)::time,actual_stock
  type(canopy_export26_trial),intent(inout)::completed
  integer,intent(out)::status
  status=E26_EXPORT
  if(.not.export_pending26)return
  if(.not.valid_export26(staged_export26,.true.))return
  if(any(.not.ieee_is_finite([time,actual_stock])))return
  if(time/=staged_export26%time.or.actual_stock/=0d0)return
  if(.not.mass_export26(staged_export26%stock0,actual_stock,staged_export26%loss))return
  if(.not.heat_export26(staged_export26%stock0,actual_stock,staged_export26%loss,staged_export26%temperature,staged_export26%heat))return
  completed=staged_export26;accepted_stock=actual_stock
  export_generation26=export_generation26+1;export_pending26=.false.
  staged_export26=canopy_export26_trial();status=0
 end subroutine

 subroutine snapshot_export26(unit)
  integer,intent(in)::unit
  ! Canonical semantic owner snapshot, not compiler padding or every B1 byte.
  write(unit)accepted_temperature,bounds,accepted_stock,observed
  write(unit)initialized,configured,stock_known,pending,sequence
  write(unit)export_policy26,export_generation26,export_pending26,export_epoch26
  write(unit)staged_export26%kind,staged_export26%policy,staged_export26%generation,staged_export26%heat_sequence,staged_export26%epoch
  write(unit)staged_export26%time,staged_export26%stock0,staged_export26%stock_seen,staged_export26%loss,staged_export26%temperature,staged_export26%heat
  write(unit)staged_export26%delayed
 end subroutine

end module
