! Real public codec calls; LEGACY_BASELINE records the three original defects.
program crop15_codec_driver
 use iso_fortran_env,only:int8
 use mod_wofost_crop_native_codec
 use mod_fmr_wofost_crop_transaction,only:fmr_wofost_crop_transaction_persistence_t
 use mod_wofost_actual_biomass_state,only:wofost_actual_biomass_state_t
 use mod_fmr_wofost_accepted_window_lineage,only:fmr_wofost_crop_event_identity_persistence_t
 implicit none
 type(fmr_wofost_crop_transaction_persistence_t)::v,t,empty
 type(wofost_actual_biomass_state_t)::bio,bioempty
 type(fmr_wofost_crop_event_identity_persistence_t)::event,eventempty
 integer::u,io,n,k
 integer(int8),allocatable::payload(:),before(:),after(:)
 allocate(v%owner%biomass,v%potential_shadow%biomass,v%owner%evolution_continuation)
 v%valid=.true.;v%owner%crop_emerged=.true.;v%owner%development_stage=1.25d0
 v%owner%biomass%root_biomass=12d0
 v%owner%biomass%retained_dead_biomass=[3d0,4d0]
 v%potential_shadow%biomass%retained_dead_biomass=[5d0,6d0]
 v%owner%biomass%leaf_biomass=[7d0,8d0]
 v%owner%biomass%specific_leaf_area=[0.1d0,0.2d0]
 v%owner%biomass%leaf_age=[1d0,2d0]
 v%root_profile%root_biomass_by_node=[2d0,3d0]
 call encode(v,payload)
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 write(u)payload;rewind(u)
#ifdef LEGACY_BASELINE
 call weather_native_crop_view(u,.true.,t,io)
#else
 call serialize_wofost_crop_view(u,.true.,t,io,WOFOST_CROP_NATIVE_COMPLETE)
#endif
 close(u)
 call check(io==0,'roundtrip read')
#ifdef LEGACY_BASELINE
 print *, 'BASELINE_MISSING_RETAINED',any(t%owner%biomass%retained_dead_biomass/=v%owner%biomass%retained_dead_biomass)
#else
 call check(all(t%owner%biomass%retained_dead_biomass==[3d0,4d0]),'actual retained')
 call check(all(t%potential_shadow%biomass%retained_dead_biomass==[5d0,6d0]),'potential retained')
#endif
 ! Public legacy reader must accept an allocated target and clear omitted state.
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call weather_native_crop_view(u,.false.,v,io);call check(io==0,'legacy write');rewind(u)
 call weather_native_crop_view(u,.true.,t,io);close(u)
#ifdef LEGACY_BASELINE
 print *, 'BASELINE_REUSED_TARGET_FAILURE',io/=0
#else
 call check(io==0,'allocated target reuse')
 call check(all(t%owner%biomass%retained_dead_biomass==0d0),'legacy actual absent retained')
 call check(all(t%potential_shadow%biomass%retained_dead_biomass==0d0),'legacy potential absent retained')
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call weather_native_crop_view(u,.false.,empty,io);call check(io==0,'empty write');rewind(u)
 call weather_native_crop_view(u,.true.,t,io);close(u)
 call check(io==0,'empty read')
 call check(.not.allocated(t%owner%biomass),'absent biomass cleared')
 call check(.not.allocated(t%owner%evolution_continuation),'absent evolution cleared')
 call check(.not.allocated(t%potential_shadow%biomass),'absent potential cleared')
 call check(.not.allocated(t%root_profile%root_biomass_by_node),'absent root array cleared')
 ! Exercise the separate established public entry points as well as the view.
 bio=v%owner%biomass
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call weather_native_biomass(u,.false.,bioempty,io);call check(io==0,'direct biomass write');rewind(u)
 call weather_native_biomass(u,.true.,bio,io);close(u)
 call check(io==0.and..not.allocated(bio%leaf_biomass),'direct biomass absent cohorts')
 call check(all(bio%retained_dead_biomass==0d0),'direct biomass absent retained')
 event%potential_root_sink_integral=[1d0,2d0];event%root_sink_reduction_integral=[3d0,4d0]
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call weather_native_event(u,.false.,eventempty,io);call check(io==0,'direct event write');rewind(u)
 call weather_native_event(u,.true.,event,io);close(u)
 call check(io==0.and..not.allocated(event%potential_root_sink_integral),'direct event absent potential')
 call check(.not.allocated(event%root_sink_reduction_integral),'direct event absent reduction')
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call weather_native_owner(u,.false.,empty%owner,io);call check(io==0,'direct owner write');rewind(u)
 t%owner=v%owner
 call weather_native_owner(u,.true.,t%owner,io);close(u)
 call check(io==0.and..not.allocated(t%owner%biomass),'direct owner absent biomass')
 call check(.not.allocated(t%owner%evolution_continuation),'direct owner absent evolution')
#endif
 t=empty;t%owner%development_stage=9d0
#ifdef LEGACY_BASELINE
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 write(u).true.;rewind(u);call weather_native_crop_view(u,.true.,t,io);close(u)
 print *, 'BASELINE_PARTIAL_READ_MUTATION',io/=0.and.t%valid
#else
 ! Every byte-prefix must fail without publishing any portion of the view.
 t=v;t%owner%development_stage=9d0
 call encode(t,before)
 do n=0,size(payload)-1
  open(newunit=u,status='scratch',access='stream',form='unformatted')
  if(n>0)write(u)payload(:n)
  rewind(u);call serialize_wofost_crop_view(u,.true.,t,io,WOFOST_CROP_NATIVE_COMPLETE);close(u)
  call check(io/=0,'truncated read rejected')
  call encode(t,after)
  call check(size(before)==size(after),'atomic size')
  call check(all(before==after),'atomic every-prefix read')
 end do
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call serialize_wofost_crop_view(u,.false.,v,io,-1)
 inquire(unit=u,pos=k);call check(io/=0.and.k==1,'unknown write schema before IO')
 write(u)payload;rewind(u)
 call serialize_wofost_crop_view(u,.true.,t,io,2);inquire(unit=u,pos=k)
 call check(io/=0.and.k==1,'unknown read schema before IO');close(u)
 call encode(t,after);call check(all(before==after),'unknown schema atomic')
 v%owner%biomass%retained_dead_biomass(1)=-1d0
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call serialize_wofost_crop_view(u,.false.,v,io,WOFOST_CROP_NATIVE_COMPLETE)
 inquire(unit=u,pos=k);close(u)
 call check(io/=0.and.k==1,'retained domain rejected before write')
 print *, 'CROP15_COMPLETE_REUSE_ABSENT_ATOMIC_SCHEMA_PASS',size(payload)
#endif
contains
 subroutine check(ok,label)
  logical,intent(in)::ok
  character(*),intent(in)::label
  if(.not.ok)then
   print *, 'FAIL ',label;stop 1
  end if
 end subroutine
 subroutine encode(x,bytes)
  type(fmr_wofost_crop_transaction_persistence_t),intent(inout)::x
  integer(int8),allocatable,intent(out)::bytes(:)
  integer::unit,st,length
  open(newunit=unit,status='scratch',access='stream',form='unformatted')
#ifdef LEGACY_BASELINE
  call weather_native_crop_view(unit,.false.,x,st)
#else
  call serialize_wofost_crop_view(unit,.false.,x,st,WOFOST_CROP_NATIVE_COMPLETE)
#endif
  call check(st==0,'encode');inquire(unit=unit,size=length)
  allocate(bytes(length));rewind(unit);read(unit)bytes;close(unit)
 end subroutine
end program
