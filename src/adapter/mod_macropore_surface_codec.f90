! Exact fixed-word encoding of the existing Rutter and Boesten process owners.
module mod_macropore_surface_codec
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_restricted_surface_evaporation,only:boesten_evaporation_state_t
  use mod_rutter_source_window_processor,only:rutter_source_state_t,rutter_source_restart_t, &
    initialize_rutter_canopy_state,restore_rutter_source_restart,RUTTER_WINDOW_OK
  use mod_interception_source_window_runtime,only:interception_source_window_t
  implicit none
  private
  integer,parameter,public::MACRO_SURFACE_WORDS=18
  public::encode_macropore_surface_fields,decode_macropore_surface_fields
contains
  subroutine encode_macropore_surface_fields(pair,canopy,time,words,ok)
    type(boesten_evaporation_state_t),intent(in)::pair
    type(rutter_source_state_t),intent(in)::canopy
    real(real64),intent(in)::time
    integer(int64),intent(out)::words(MACRO_SURFACE_WORDS)
    logical,intent(out)::ok
    type(rutter_source_restart_t)::r
    real(real64)::v(13)
    integer::status
    ok=.false.;words=0
    call canopy%export_restart(r,status)
    if(status/=RUTTER_WINDOW_OK)return
    if(.not.all(ieee_is_finite([pair%spev,pair%saev,time])))return
    if(min(pair%spev,pair%saev)<0d0)return
    if(r%schema/=0.and.r%schema/=2)return
    if(r%schema==2)then
      if(r%source_progress%accepted_until/=time)return
    endif
    v=[pair%spev,pair%saev,r%canopy_storage_cm,r%source_progress%t0,r%source_progress%t1, &
      r%source_progress%aggregate,r%source_progress%accepted_until,r%parameters%vegetation_cover_fraction, &
      r%parameters%canopy_storage_capacity_cm,r%parameters%interception_evaporation_capacity_cm_per_day, &
      r%parameters%potential_transpiration_dry_cm_per_day,r%parameters%potential_transpiration_wet_cm_per_day, &
      r%parameters%surface_irrigation_cm_per_day]
    if(any(.not.ieee_is_finite(v)))return
    if(r%canopy_storage_cm<0d0)return
    if(r%schema==2)then
      if(.not.r%parameters%bound)return
      if(v(8)<0d0.or.v(8)>1d0.or.minval(v(9:13))<0d0)return
      if(r%canopy_storage_cm>r%parameters%canopy_storage_capacity_cm)return
    endif
    words(1:2)=transfer(v(1:2),[0_int64],2)
    words(3)=int(r%schema,int64);words(4)=transfer(v(3),0_int64)
    words(5:6)=[int(r%source_progress%schema,int64),r%source_progress%id]
    words(7:10)=transfer(v(4:7),[0_int64],4)
    words(11)=merge(1_int64,0_int64,r%parameters%bound)
    words(12:17)=transfer(v(8:13),[0_int64],6)
    words(18)=merge(1_int64,0_int64,r%parameters%surface_irrigation_is_intercepted)
    ok=.true.
  end subroutine

  subroutine decode_macropore_surface_fields(words,time,pair,canopy,ok)
    integer(int64),intent(in)::words(MACRO_SURFACE_WORDS)
    real(real64),intent(in)::time
    type(boesten_evaporation_state_t),intent(out)::pair
    type(rutter_source_state_t),intent(out)::canopy
    logical,intent(out)::ok
    type(rutter_source_restart_t)::r
    type(interception_source_window_t)::window
    integer(int64)::again(MACRO_SURFACE_WORDS)
    integer,parameter::real_indices(13)=[1,2,4,7,8,9,10,12,13,14,15,16,17]
    integer::i,status
    logical::encoded
    ok=.false.
    if(words(3)/=0.and.words(3)/=2)return
    if(words(5)/=0.and.words(5)/=1)return
    if(any(words([11,18])<0).or.any(words([11,18])>1))return
    do i=1,size(real_indices)
      if(iand(words(real_indices(i)),int(z'7FF0000000000000',int64))==int(z'7FF0000000000000',int64))return
    enddo
    pair%spev=transfer(words(1),0d0);pair%saev=transfer(words(2),0d0)
    r%schema=int(words(3));r%canopy_storage_cm=transfer(words(4),0d0)
    r%source_progress%schema=int(words(5));r%source_progress%id=words(6)
    r%source_progress%t0=transfer(words(7),0d0);r%source_progress%t1=transfer(words(8),0d0)
    r%source_progress%aggregate=transfer(words(9),0d0);r%source_progress%accepted_until=transfer(words(10),0d0)
    r%parameters%bound=words(11)==1
    r%parameters%vegetation_cover_fraction=transfer(words(12),0d0)
    r%parameters%canopy_storage_capacity_cm=transfer(words(13),0d0)
    r%parameters%interception_evaporation_capacity_cm_per_day=transfer(words(14),0d0)
    r%parameters%potential_transpiration_dry_cm_per_day=transfer(words(15),0d0)
    r%parameters%potential_transpiration_wet_cm_per_day=transfer(words(16),0d0)
    r%parameters%surface_irrigation_cm_per_day=transfer(words(17),0d0)
    r%parameters%surface_irrigation_is_intercepted=words(18)==1
    if(r%schema==0)then
      call initialize_rutter_canopy_state(r%canopy_storage_cm,canopy,status)
    else
      if(.not.r%parameters%bound)return
      call restore_rutter_source_restart(r,window,canopy,status)
    endif
    if(status/=RUTTER_WINDOW_OK)return
    call encode_macropore_surface_fields(pair,canopy,time,again,encoded)
    if(.not.encoded)return
    ok=all(words==again)
  end subroutine
end module
