"""Source-bound adapter driver; all physics calls the real production module."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='55c8d2d69b9ef5653bb7c123f429410b9b2bf350'
TEMPLATE='tests/nomacro_energy08/driver.f90'
CONTROL=""" call get_command_argument(3,selection);call get_command_argument(4,attack)
 control_request=r
 do i=1,n
  call initialize_linear_mixture_sensible_storage_parameters(.45d0,1.2d0,4.18d0,.001212d0,0d0, &
   control_request%material(i),status)
  if(status/=LMSS_OK)error stop 'internal control material'
 end do
 control_request%water0=.2d0;control_request%water1=.2d0;control_request%temperature0=10d0
 control_request%conductance=.2d0;control_request%water_face=0d0;control_request%gas_face=0d0
 control_request%water_in=0d0;control_request%water_out=0d0;control_request%gas_in=0d0;control_request%gas_out=0d0
 control_request%water_source_t=20d0;control_request%gas_source_t=20d0
 control_request%water_source_available=.true.;control_request%gas_source_available=.true.
 control_request%water_boundary_available=.true.;control_request%gas_boundary_available=.true.
 control_request%heat_into=0d0;control_request%contact=0d0
 control_request%heat_available=.true.;control_request%contact_available=.true.
 control_request%phase_change_active=.false.;control_request%vapor_active=.false.;control_request%snow_active=.false.
 control_request%macro_active=.false.;control_request%mechanical_active=.false.
 control_before=request_bytes(control_request)
 if(n>=2)then
  call trial_soil_energy08(control_request,control,12d0)
 else
  call trial_soil_energy08(control_request,control)
 end if
 if(.not.control%produced.or.request_bytes(control_request)/=control_before)error stop 'invalid internal control'
 control_snapshot=result_bytes(control)
 select case(trim(attack))
 case('missing-gas-face');deallocate(r%gas_face)
 case('short-water1');r%water1=r%water1(:n-1)
 case('uninitialized-material');r%material(1)%initialized=.false.
 case('nan-final-water');r%water1(n)=ieee_value(0d0,ieee_quiet_nan)
 end select
 before=request_bytes(r)
 if(trim(selection)=='none')then
  call trial_soil_energy08(r,answer)
 else
  read(selection,*)target
  call trial_soil_energy08(r,answer,target)
 end if
 if(request_bytes(r)/=before)error stop 'trial mutated complete request bytes'
 if(.not.answer%produced)then
  if(answer%top_temperature_constrained.or.answer%top_reaction_energy/=0d0.or. &
   allocated(answer%temperature).or.allocated(answer%conductive_energy).or.allocated(answer%water_energy).or. &
   allocated(answer%gas_energy).or.allocated(answer%cell_storage_change).or. &
   allocated(answer%cell_external_energy).or.allocated(answer%cell_residual))error stop 'refusal leaked trial state or reaction'
 end if
 if(n>=2)then
  call trial_soil_energy08(control_request,retry,12d0)
 else
  call trial_soil_energy08(control_request,retry)
 end if
 if(result_bytes(retry)/=control_snapshot.or.request_bytes(control_request)/=control_before) &
  error stop 'same-process refusal/query poisoned direct retry'
 print '(a)','REQUEST_BYTE_EXACT_AND_SAME_PROCESS_CONTROL_RETRY_PASS'
"""
HELPERS="""
contains
 subroutine put_real(u,v)
  integer,intent(in)::u
  real(real64),allocatable,intent(in)::v(:)
  write(u)allocated(v)
  if(allocated(v))write(u)size(v),v
 end subroutine
 subroutine put_logical(u,v)
  integer,intent(in)::u
  logical,allocatable,intent(in)::v(:)
  write(u)allocated(v)
  if(allocated(v))write(u)size(v),v
 end subroutine
 function request_bytes(v)result(b)
  type(soil_energy08_request_t),intent(in)::v
  character(:),allocatable::b
  integer::unit,bytes
  open(newunit=unit,status='scratch',access='stream',form='unformatted')
  write(unit)allocated(v%material)
  if(allocated(v%material))write(unit)size(v%material),v%material
  call put_real(unit,v%dz);call put_real(unit,v%water0);call put_real(unit,v%water1)
  call put_real(unit,v%temperature0);call put_real(unit,v%conductance)
  call put_real(unit,v%water_face);call put_real(unit,v%gas_face)
  call put_real(unit,v%water_in);call put_real(unit,v%water_out)
  call put_real(unit,v%gas_in);call put_real(unit,v%gas_out)
  call put_real(unit,v%water_source_t);call put_real(unit,v%gas_source_t)
  call put_logical(unit,v%water_source_available);call put_logical(unit,v%gas_source_available)
  write(unit)v%water_boundary_t,v%gas_boundary_t,v%water_boundary_available,v%gas_boundary_available
  write(unit)v%heat_into,v%contact,v%contact_t,v%heat_available,v%contact_available
  write(unit)v%phase_change_active,v%vapor_active,v%snow_active,v%macro_active,v%mechanical_active
  inquire(unit,size=bytes);allocate(character(bytes)::b);rewind(unit);read(unit)b;close(unit)
 end function
 function result_bytes(v)result(b)
  type(soil_energy08_result_t),intent(in)::v
  character(:),allocatable::b
  integer::unit,bytes
  open(newunit=unit,status='scratch',access='stream',form='unformatted')
  write(unit)v%status,v%produced,v%complete_for_soil_contract,v%full_swap_energy_complete
  write(unit)v%top_temperature_constrained,v%top_reaction_energy,v%storage_change,v%external_energy,v%residual
  call put_real(unit,v%temperature);call put_real(unit,v%conductive_energy)
  call put_real(unit,v%water_energy);call put_real(unit,v%gas_energy)
  call put_real(unit,v%cell_storage_change);call put_real(unit,v%cell_external_energy);call put_real(unit,v%cell_residual)
  inquire(unit,size=bytes);allocate(character(bytes)::b);rewind(unit);read(unit)b;close(unit)
 end function
"""
def generate():
 raw=subprocess.check_output(['git','cat-file','blob',BASE+':'+TEMPLATE],cwd=ROOT)
 body=raw.decode().replace('\r\n','\n')
 assert body==(ROOT/TEMPLATE).read_text()
 body=body.replace('program energy08_driver','program energy12_driver')
 body=body.replace(' use mod_soil_energy08',' use ieee_arithmetic,only:ieee_value,ieee_quiet_nan\n use mod_soil_energy08')
 body=body.replace('type(soil_energy08_result_t)::answer','type(soil_energy08_result_t)::answer,control,retry\n type(soil_energy08_request_t)::control_request\n character(:),allocatable::before,control_before,control_snapshot\n character(len=64)::selection,attack\n real(real64)::target')
 needle=' call trial_soil_energy08(r,answer)';assert body.count(needle)==1;body=body.replace(needle,CONTROL.rstrip())
 body=body.replace(' close(out)'," write(out,'(a,1x,l1,1x,es26.17e3)')'CONSTRAINT',answer%top_temperature_constrained,answer%top_reaction_energy\n close(out)")
 body=body.replace('end program',HELPERS+'end program')
 return body,raw

