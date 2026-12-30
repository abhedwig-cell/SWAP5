program actual
use iso_fortran_env,only:real64
use mod_b2_surface_phase_pool
use mod_b2_canopy_interval
use mod_b2_saturation_vapor
use mod_operational_b2_wet_callback
implicit none
type(b2_phase_pool_parameters_t)::p
type(b2_phase_pool_state_t)::base
type(b2_phase_pool_forcing_t)::caught
type(operational_wet_context_t)::ctx
type(operational_wet_receipt_t)::raw,packed
type(b2_canopy_interval_result_t)::allocation
real(real64)::rho,qw,qd,ew,dry,td
integer::i,s,u,v,n
integer(kind=1),allocatable::oldbytes(:),newbytes(:)
p%phase%available=.true.;p%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=58
p%retention=.05d0;p%pond_capacity=2;p%snow_density=200;p%ice_density=917;p%water_density=1000
p%snow_k=.2d0;p%ice_k=2.2d0;p%water_k=.6d0
base%water%liquid=6.3633297171554161d-18;base%water%temperature=11.159583961276688d0
caught%rain_c=21.511460637902758d0;caught%snow_c=0
call prepare_operational_wet_context(p,base,4.3466999999994176d0,caught,ctx,s)
print *,'context',s
if(s/=0)stop 1
call select_operational_wet_mode(ctx,1)
rho=98827.640625d0/(287.05d0*(21.511460637902758d0+273.15d0)*(1+.609133d0*.0052633723244071007d0))
call b2_saturation_specific_humidity(2,6.519872724365178d0,98827.640625d0,.false.,qw,s)
ew=rho*(qw-.014315202714558627d0)/245.25715163182650d0*1945.6171877682209d0
call trial_b2_canopy_signed_interval(base%water%liquid,0d0,ew,0d0,4.3466999999994176d0,allocation)
print *,'selected_branch1_allocation',ew,allocation%mean_wet_fraction,allocation%dry_condensation_mm
 do i=-1,1
 td=19.407381861857541d0+i*1d-4
 call b2_saturation_specific_humidity(2,td,98827.640625d0,.false.,qd,s)
 dry=rho*(qd-.014315202714558627d0)/245.25715163182650d0*1945.6171877682209d0
 call trial_operational_wet_callback(ctx,6.519872724365178d0,ew,dry,0d0,0d0,td,19.147819386607114d0,raw)
 call trial_operational_wet_callback(ctx,6.519872724365178d0,ew,0d0,0d0,0d0,td,19.147819386607114d0,packed)
 print *,'point',i,td,dry,'raw',raw%available,raw%status,raw%canopy%status,'selected',packed%available,packed%status,packed%canopy%status,packed%canopy%allocation%mean_wet_fraction
 if(.not.packed%available.or..not.packed%canopy%phase%ledger%admissible)stop 2
 if(i==-1.and.raw%available)stop 3
 if(i>=0)call same(raw,packed)
 enddo
! The admissible condensing graph uses ec0=min(0,raw): unchanged material.
td=19.407381861857541d0-1d-4
call b2_saturation_specific_humidity(2,td,98827.640625d0,.false.,qd,s)
dry=rho*(qd-.014315202714558627d0)/245.25715163182650d0*1945.6171877682209d0
call trial_b2_canopy_signed_interval(base%water%liquid,0d0,ew,dry,4.3466999999994176d0,allocation)
if(allocation%dry_condensation_mm<=0)stop 10
call trial_operational_wet_callback(ctx,6.519872724365178d0,ew,dry,allocation%dry_condensation_mm,0d0,td,19.147819386607114d0,raw)
call trial_operational_wet_callback(ctx,6.519872724365178d0,ew,min(0d0,dry),allocation%dry_condensation_mm,0d0,td,19.147819386607114d0,packed)
call same(raw,packed)
! Exactly full wet area: raw dry condensation has no represented area.
base%water%liquid=4.3466999999994176d0
call prepare_operational_wet_context(p,base,4.3466999999994176d0,caught,ctx,s)
if(s/=0)stop 4
call select_operational_wet_mode(ctx,1)
call trial_operational_wet_callback(ctx,6.519872724365178d0,ew,-.01d0,0d0,0d0,td,19.147819386607114d0,raw)
call trial_operational_wet_callback(ctx,6.519872724365178d0,ew,0d0,0d0,0d0,td,19.147819386607114d0,packed)
call same(raw,packed)
! Empty and genuine subnormal inventories; signed-zero demand is retained by
! the native allocation, never discarded by a stock/fraction floor.
do i=0,1
base%water%liquid=0
if(i==1)base%water%liquid=nearest(0d0,1d0)
call prepare_operational_wet_context(p,base,4.3466999999994176d0,caught,ctx,s)
if(s/=0)stop 5
call select_operational_wet_mode(ctx,1)
call trial_operational_wet_callback(ctx,11.159583961276688d0,0d0,-0d0,0d0,0d0,td,19.147819386607114d0,raw)
call trial_operational_wet_callback(ctx,11.159583961276688d0,0d0,0d0,0d0,0d0,td,19.147819386607114d0,packed)
call same(raw,packed)
enddo
print *,'PASS exact actual graph packing repaired; native state/ports/E13 words exact; explicit internal allocation zero signs recorded'
contains
subroutine dump(y,name)
type(operational_wet_receipt_t),intent(in)::y
character(*),intent(in)::name
integer::z
open(newunit=z,file=name,access='stream',form='unformatted',status='replace')
write(z)y%available,y%empty_gauge,y%status,y%coordinate_mode,y%heat_j_m2,y%target_c,y%target_ice_fraction,y%condensed_specific_j_kg
write(z)y%canopy%produced,y%canopy%status,y%canopy%allocation
write(z)y%canopy%liquid_throughfall,y%canopy%ice_throughfall,y%canopy%snow_ice_throughfall
write(z)y%canopy%phase%status,y%canopy%phase%native_status,y%canopy%phase%produced,y%canopy%phase%empty_endpoint,y%canopy%phase%candidate
write(z)y%canopy%phase%runoff,y%canopy%phase%infiltration,y%canopy%phase%pond_liquid,y%canopy%phase%swe,y%canopy%phase%resistance_m2_k_w
write(z)y%canopy%phase%liquid_specific_j_kg,y%canopy%phase%vapor_specific_j_kg,y%canopy%phase%ice_vapor_export
write(z)y%canopy%phase%caloric%t0,y%canopy%phase%caloric%t1,y%canopy%phase%caloric%m0,y%canopy%phase%caloric%m1
write(z)y%canopy%phase%caloric%source_in,y%canopy%phase%caloric%source_out,y%canopy%phase%caloric%source_t
write(z)y%canopy%phase%caloric%face,y%canopy%phase%caloric%boundary_t,y%canopy%phase%caloric%transfer
write(z)y%canopy%phase%caloric%heat,y%canopy%phase%caloric%conduction
write(z)y%canopy%phase%ledger%status,y%canopy%phase%ledger%evaluated,y%canopy%phase%ledger%admissible
write(z)y%canopy%phase%ledger%mass_residual,y%canopy%phase%ledger%energy_residual,y%canopy%phase%ledger%u0,y%canopy%phase%ledger%u1
write(z)y%canopy%phase%ledger%phase_energy_face,y%canopy%phase%ledger%net_energy
close(z)
end subroutine
subroutine same(a,b)
type(operational_wet_receipt_t),intent(in)::a,b
integer::k
if(.not.a%available.or..not.b%available)stop 6
call dump(a,'old.bin');call dump(b,'new.bin')
inquire(file='old.bin',size=n)
allocate(oldbytes(n),newbytes(n))
open(newunit=u,file='old.bin',access='stream',form='unformatted',status='old');read(u)oldbytes;close(u)
open(newunit=v,file='new.bin',access='stream',form='unformatted',status='old');read(v)newbytes;close(v)
if(any(oldbytes/=newbytes))then
 ! Explicit, retained allocation representation corrections. At O0 an input
 ! negative zero also propagates into the unused wet-dew zero. No native
 ! state/source/heat/ledger bytes may differ; raw streams stay untouched.
 do k=1,n
  if(oldbytes(k)==newbytes(k))cycle
  if(k/=92.and.k/=116)stop 7
  if(oldbytes(k)/=0.or.newbytes(k)/=-128)stop 8
  if(k==92.and.(a%canopy%allocation%dew_mm/=0.or.b%canopy%allocation%dew_mm/=0))stop 9
  if(k==116.and.(a%canopy%allocation%dry_condensation_mm/=0.or.b%canopy%allocation%dry_condensation_mm/=0))stop 9
 enddo
 print *,'EXPECTED_INTERNAL_ALLOCATION_ZERO_SIGNS_ONLY',count(oldbytes/=newbytes)
endif
deallocate(oldbytes,newbytes)
end subroutine
end program
