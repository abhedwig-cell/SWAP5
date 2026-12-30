! Real native globals + PW31/E13, synthetic I/O lineage only; no field claim.
program capacity_reconcile_contract
 use iso_fortran_env,only:real64
 use MOD_integral,only:isintc
 use plant_interface,only:sicact
 use mod_operational_b2_native_daily
 use mod_operational_b2_boundary
 use mod_operational_b2_snow
 use mod_operational_b2_capacity_event
 use mod_b2_surface_phase_pool
 use MOD_grid,only:numnod,dz
 use MOD_SoilTemperature,only:tsoil
 use MOD_snow,only:ssnow,slw
 use MOD_swap_mp,only:wasrdm1,wasrdm2,iqmpoutdrrap
 use MOD_re_global,only:qrosum
 use MOD_integral,only:igrai,isnrai,igsnow,igird,irunon,iqssdi,iqbup,iqbdo, &
  iintc,iruno,iqrot,iepd,ievap,isubl,iqdra
 use variables,only:theta,h,pond,gwl,dt,t1900,tstart,spev,saev,reva,epd,qtop
 implicit none
 type(b2_phase_pool_forcing_t)::zero
 type(operational_snow_snapshot_t)::snow0
 type(b2_phase_pool_state_t)::cw0
 type(operational_capacity_event_t)::event
 type(operational_snow_flux_t)::transfer
 character(40)::arg
 real(real64)::pond0,old_isintc,once_l,once_i,once_pond,once_isintc
 integer::status
 numnod=5;dz(1:5)=[21d0,3d0,37d0,43d0,117d0]
 theta(1:5)=.3d0;h(1:5)=-50;tsoil(1:5)=10;gwl=-100
 pond=0;ssnow=0;slw=0;wasrdm1=0;wasrdm2=0;spev=0;saev=0
 qrosum=0;reva=0;epd=0;qtop=0
 igrai=0;isnrai=0;igsnow=0;igird=0;irunon=0;iqssdi=0;iqbup=0;iqbdo=0
 iqmpoutdrrap=0;iintc=0;iruno=0;iqrot=0;iepd=0;ievap=0;isubl=0;iqdra=0
 operational_pool%phase%available=.true.;operational_pool%phase%owner='native-daily-IO-test-only'
 operational_pool%phase%ice_cp=2100;operational_pool%phase%tmin=-50;operational_pool%phase%tmax=50
 operational_pool%pond_capacity=100;operational_pool%retention=.07d0
 operational_pool%snow_density=200;operational_pool%ice_density=917;operational_pool%water_density=1000
 operational_pool%snow_k=.3d0;operational_pool%ice_k=2.2d0;operational_pool%water_k=.6d0
 operational_canopy_base%water%liquid=.26259947914506143d0
 operational_canopy_base%water%ice=.12645385418827568d0
 operational_canopy_base%water%temperature=0;operational_canopy_base%snow_ice=.11747862618949104d0
 operational_request%canopy_capacity_mm=1;isintc=0
 sicact=(operational_canopy_base%water%liquid+operational_canopy_base%water%ice)/10
 call initialize_operational_snow(0d0,'EMPTY_INITIAL_STOCK',status)
 if(status/=0)error stop 'native daily test snow initialization'
 tstart=45291d0;t1900=tstart;dt=.5d0
 call get_command_argument(1,arg)
 ! Repeated tentative calls represent discarded corrector/retry I/O snapshots.
 call begin_native_daily()
 call begin_native_daily()
 call step()
 if(arg=='duplicate')call accept_native_daily()
 t1900=t1900+dt
 call clock_native_daily()
 ! No-release accepted-clock call preserves canonical state and native carry.
 old_isintc=isintc;cw0=operational_canopy_base;pond0=pond
 call operational_b2_reconcile_capacity()
 if(isintc/=old_isintc.or.pond/=pond0.or.operational_canopy_base%water%liquid/=cw0%water%liquid.or. &
  operational_canopy_base%water%ice/=cw0%water%ice)error stop 'no release path mutated physical state'
 call emit_native_daily() ! Partial day must NOT write a data row.
 call begin_native_daily()
 call step()
 t1900=t1900+dt
 call clock_native_daily()
 ! Actual represented mixed-stock packet, at an accepted clock boundary.
 operational_request%canopy_capacity_mm=.38905333333333708d0
 cw0=operational_canopy_base;pond0=pond;old_isintc=isintc
 call operational_b2_reconcile_capacity()
 if(operational_canopy_base%water%liquid/=.26259947914506138d0)error stop 'native retained liquid'
 if(operational_canopy_base%water%ice/=cw0%water%ice.or.operational_canopy_base%snow_ice/=cw0%snow_ice) &
  error stop 'unreleased ice/tracer changed'
 if(pond-pond0/=5.5511151231257827d-18)error stop 'native pond did not receive actual release'
 if(isintc-old_isintc/=-5.5511151231257827d-18)error stop 'native interception carry not reconciled'
 once_l=operational_canopy_base%water%liquid;once_i=operational_canopy_base%water%ice
 once_pond=pond;once_isintc=isintc
 call operational_b2_reconcile_capacity()
 if(operational_canopy_base%water%liquid/=once_l.or.operational_canopy_base%water%ice/=once_i.or. &
  pond/=once_pond.or.isintc/=once_isintc)error stop 'duplicate reconciliation is not no-op'
 call emit_native_daily()
 ! Next day must start at the actual post-event state, not the pre-event CW.
 dt=1
 call begin_native_daily()
 call step()
 t1900=t1900+dt
 call clock_native_daily()
 call emit_native_daily()
 print '(a)','PASS exact post-accepted mixed capacity event, duplicate/no-release, native daily lineage; component only'
contains
 subroutine step()
  call observe_operational_snow(snow0,status)
  if(status/=0)error stop 'native daily test step stock'
  call trial_b2_surface_phase_pool(operational_pool,snow0%pool,zero,operational_ground_candidate)
  call trial_b2_surface_phase_pool(operational_pool,operational_canopy_base,zero,operational_canopy_candidate%phase)
  if(.not.operational_ground_candidate%produced.or..not.operational_canopy_candidate%phase%produced) &
   error stop 'native daily test PW31 receipt'
  operational_result%produced=.true.
  operational_ground_information%bare_soil=.true.
  operational_ground_information%energy_residual_j_m2=0
  ! Zero-flow accepted interval retains canonical stock; actual PW31/E13
  ! requests/receipts above supply all finite phase ledgers and energy values.
  call accept_native_daily()
 end subroutine
end program
