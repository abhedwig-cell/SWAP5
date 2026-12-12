! Immutable original aquifer input context for the new active-RIA composition.
! The original reader calls capture before native hydration or any model step.
module hybrid_ria12_active_aquifer_inputs
 use iso_fortran_env,only:int64,real64
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::ria12_aquifer_inputs_capture,ria12_aquifer_inputs_checkpoint
 integer(int64),save::expected(5)=0_int64
 logical,save::captured=.false.
contains
 subroutine ria12_aquifer_inputs_capture(values)
  real(real64),intent(in)::values(5)
  integer(int64)::bits(5)
  if(.not.all(ieee_is_finite(values)))error stop 'Nonfinite original RIA aquifer input'
  bits=transfer(values,bits)
  if(captured)then
   if(any(bits/=expected))error stop 'Changed original RIA aquifer input context'
  else
   expected=bits;captured=.true.
  end if
 end subroutine
 subroutine ria12_aquifer_inputs_checkpoint(unit,restoring)
  integer,intent(in)::unit
  logical,intent(in)::restoring
  character(8)::marker
  integer::header(2),witness(2),ios
  integer(int64)::bits(5),paired(5)
  if(.not.captured)error stop 'Missing original reader RIA aquifer input capture'
  if(restoring)then
   read(unit,iostat=ios)marker,header,witness,bits,paired
   if(ios/=0)error stop 'Incomplete original RIA aquifer input binding'
   if(marker/='S5AQIN01'.or.any(header/=[1,5]).or.any(witness/=[1,5])) &
    error stop 'Foreign original RIA aquifer input binding domain'
   if(any(bits/=expected).or.any(paired/=expected)) &
    error stop 'Foreign original RIA aquifer input parameters/witness'
  else
   write(unit)'S5AQIN01',[1,5],[1,5],expected,expected
  end if
 end subroutine
end module
