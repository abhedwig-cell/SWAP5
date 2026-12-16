! Read-only validation of an already identity-checked typed native owner.
! No file, calendar, new physical state or solver authority.
module mod_fmr_standard_macro_initial_owner
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_transaction_reference,only:transaction_state_t
  use mod_kernel_transactions,only:kernel_committed_state_t
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t,fmr_b110_boesten_macropore_state_t
  use mod_fmr_runtime_core,only:FMR_OPTIONAL_STATE_LAYOUT_MACROPORE,FMR_OPTIONAL_STATE_LAYOUT_BOESTEN_MACROPORE, &
    FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE
  use mod_macropore_standard_codec,only:encode_macropore_standard_words
  use mod_macropore_surface_codec,only:encode_macropore_surface_fields,MACRO_SURFACE_WORDS
  use mod_restricted_surface_evaporation,only:boesten_evaporation_state_t
  implicit none
  private
  public::standard_macro_initial_owner_matches
contains
  logical function same_finite_bits(a,b)result(ok)
    real(real64),intent(in)::a(:),b(:)
    integer(int64),allocatable::wa(:),wb(:)
    ok=.false.;if(size(a)/=size(b))return
    wa=transfer(a,[0_int64],size(a));wb=transfer(b,[0_int64],size(b))
    if(any(iand(wa,int(z'7FF0000000000000',int64))==int(z'7FF0000000000000',int64)))return
    if(any(iand(wb,int(z'7FF0000000000000',int64))==int(z'7FF0000000000000',int64)))return
    ok=all(wa==wb)
  end function
  logical function standard_macro_initial_owner_matches(owner,lineage,time,layout,initial,pair)result(ok)
    type(kernel_committed_state_t),intent(in)::owner
    integer(int64),intent(in)::lineage,layout
    real(real64),intent(in)::time
    type(fmr_b110_physical_state_t),intent(in)::initial
    type(boesten_evaporation_state_t),intent(in)::pair
    class(transaction_state_t),allocatable::snapshot
    integer(int64),allocatable::a(:),b(:)
    integer(int64)::sa(MACRO_SURFACE_WORDS),sb(MACRO_SURFACE_WORDS)
    logical::found,encoded
    real(real64)::clock
    ok=.false.
    if(.not.owner%ready().or.owner%current_revision()<0.or.owner%current_lineage_id()/=lineage)return
    call owner%current_time(clock,found);if(.not.found)return
    if(.not.same_finite_bits([clock],[time]))return
    call owner%snapshot(snapshot,found);if(.not.found)return
    select type(q=>snapshot)
    class is(fmr_b110_physical_state_t)
      if(q%active_nodes/=initial%active_nodes)return
      if(.not.allocated(q%pressure_head).or..not.allocated(q%water_content).or..not.allocated(q%macropore))return
      if(.not.allocated(initial%pressure_head).or..not.allocated(initial%water_content).or..not.allocated(initial%macropore))return
      if(allocated(q%snow).or.allocated(q%soil_temperature).or.allocated(q%salt).or.allocated(q%hysteresis).or. &
        allocated(q%reactive_solute).or.allocated(q%micro_drought_factor_carry))return
      if(.not.same_finite_bits(q%pressure_head,initial%pressure_head))return
      if(.not.same_finite_bits(q%water_content,initial%water_content))return
      if(.not.same_finite_bits([q%ponding_depth,q%groundwater_level],[initial%ponding_depth,initial%groundwater_level]))return
      call encode_macropore_standard_words(q%macropore,a,encoded);if(.not.encoded)return
      call encode_macropore_standard_words(initial%macropore,b,encoded);if(.not.encoded)return
      if(size(a)/=size(b))return
      if(any(a/=b))return
    class default
      return
    end select
    select type(q=>snapshot)
    type is(fmr_b110_physical_state_t)
      if(layout/=FMR_OPTIONAL_STATE_LAYOUT_MACROPORE.or.allocated(q%rutter).or.allocated(initial%rutter))return
    type is(fmr_b110_boesten_macropore_state_t)
      if(layout/=FMR_OPTIONAL_STATE_LAYOUT_BOESTEN_MACROPORE.and.layout/=FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE)return
      if(.not.same_finite_bits([q%boesten_evaporation%spev,q%boesten_evaporation%saev],[pair%spev,pair%saev]))return
      if(layout==FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE)then
        if(.not.allocated(q%rutter).or..not.allocated(initial%rutter))return
        call encode_macropore_surface_fields(q%boesten_evaporation,q%rutter,time,sa,encoded);if(.not.encoded)return
        call encode_macropore_surface_fields(pair,initial%rutter,time,sb,encoded);if(.not.encoded)return
        if(any(sa/=sb))return
      else
        if(allocated(q%rutter).or.allocated(initial%rutter))return
      endif
    class default
      return
    end select
    ok=.true.
  end function
end module
