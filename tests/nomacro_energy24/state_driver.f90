program finite_canopy_state24
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_canopy_state24
 implicit none
 integer::status,k,unit,witness,before_witness,ios
 real(real64)::s0,s1,t0,inflow,vapor,prior(5),after(5),temperature,nan,checkpoint_value
 logical::exists
 nan=ieee_value(0d0,ieee_quiet_nan)
 call configure_state24([0d0,80d0],18d0,status);if(status/=0)error stop 'INIT'
 do k=1,8
  call observe_inventory24(real(k,real64),.25d0,.002d0,.002d0,.0001d0,.0001d0,0d0,.01d0,status)
  if(status/=0)error stop 'OBSERVE'
  call inventory24(real(k,real64),.25d0,.002d0,s0,s1,t0,inflow,vapor,witness,status)
  if(status/=0)error stop 'GET'
  prior=[s0,s1,t0,inflow,vapor];before_witness=witness
  select case(k)
  case(1);call inventory24(real(k+1,real64),.25d0,.002d0,s0,s1,t0,inflow,vapor,witness,status)
  case(2);call inventory24(real(k,real64),.5d0,.002d0,s0,s1,t0,inflow,vapor,witness,status)
  case(3);call inventory24(real(k,real64),.25d0,.003d0,s0,s1,t0,inflow,vapor,witness,status)
  case(4);call commit_inventory24(real(k,real64),.25d0,-1d0,status)
  case(5);call commit_inventory24(real(k,real64),.25d0,nan,status)
  case(6);call commit_inventory24(real(k+1,real64),.25d0,20d0,status)
  case(7)
   open(newunit=unit,status='scratch',access='stream',form='unformatted')
   call checkpoint_state24(unit,.false.,status);close(unit)
  case(8);call observe_inventory24(real(k,real64),.25d0,.002d0,.002d0,.0001d0,.0001d0,0d0,.01d0,status)
  endselect
  if(status==0)error stop 'EXPECTED_REFUSAL'
  call inventory24(real(k,real64),.25d0,.002d0,s0,s1,t0,inflow,vapor,witness,status)
  after=[s0,s1,t0,inflow,vapor]
  if(status/=0.or.witness/=before_witness.or.any(transfer(prior,[0_int64],5)/=transfer(after,[0_int64],5))) &
   error stop 'REFUSAL_MUTATED_PENDING_OR_ACCEPTED_STATE'
  temperature=18d0+.01d0*k
  call commit_inventory24(real(k,real64),.25d0,temperature,status);if(status/=0)error stop 'RETRY'
  call inventory24(real(k,real64),.25d0,.002d0,s0,s1,t0,inflow,vapor,witness,status)
  if(status==0)error stop 'WITNESS_REUSE'
  open(newunit=unit,file='state.bin',status='replace',access='stream',form='unformatted')
  call checkpoint_state24(unit,.false.,status);if(status/=0)error stop 'WRITE'
  inquire(unit=unit,size=ios);if(ios/=8)error stop 'STATE_NOT_EIGHT_BYTES'
  rewind(unit);read(unit)checkpoint_value
  if(transfer(checkpoint_value,0_int64)/=transfer(temperature,0_int64))error stop 'STATE_BITS'
  rewind(unit);call checkpoint_state24(unit,.true.,status);close(unit)
  if(status/=0)error stop 'READ'
  ! Configuration after native restore may validate but cannot reset T to18.
  call configure_state24([0d0,80d0],18d0,status);if(status/=0)error stop 'RESTORE_CONFIG'
  write(*,'(a,1x,i0,1x,es26.17e3)')'STATE24',k,checkpoint_value
 enddo
 ! A rejected native candidate cannot overwrite the last accepted temperature.
 open(newunit=unit,file='bad.bin',status='replace',access='stream',form='unformatted')
 write(unit)nan;rewind(unit);call checkpoint_state24(unit,.true.,status);close(unit)
 if(status==0)error stop 'NAN_NATIVE_ACCEPTED'
 call observe_inventory24(9d0,.25d0,.002d0,.002d0,.0001d0,.0001d0,0d0,.01d0,status)
 if(status/=0)error stop 'NATIVE_RETRY_OBSERVE'
 call inventory24(9d0,.25d0,.002d0,s0,s1,t0,inflow,vapor,witness,status)
 if(status/=0.or.transfer(t0,0_int64)/=transfer(temperature,0_int64))error stop 'NATIVE_REFUSAL_MUTATION'
 call commit_inventory24(9d0,.25d0,t0,status);if(status/=0)error stop 'FINAL_COMMIT'
 ! Once a live stock has been accepted, unowned crop/capacity changes refuse.
 call observe_inventory24(10d0,.25d0,.001d0,.001d0,0d0,0d0,0d0,.01d0,status)
 if(status==0)error stop 'UNOWNED_STOCK_CHANGE'
 call observe_inventory24(10d0,.25d0,.002d0,.002d0,0d0,0d0,.001d0,.01d0,status)
 if(status==0)error stop 'UNOWNED_CAPLOSS'
 call observe_inventory24(10d0,.25d0,.002d0,.002d0,0d0,0d0,0d0,.01d0,status)
 if(status/=0)error stop 'FINAL_VALID_STOCK'
 call commit_inventory24(10d0,.25d0,temperature,status);if(status/=0)error stop 'FINAL_VALID_COMMIT'
 write(*,'(a)')'STATE24_NATIVE_REFUSAL_CONTINUITY_PASS'
end program
