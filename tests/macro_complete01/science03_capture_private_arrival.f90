! Read-only diagnostic snapshot of one literal private FMR half-step owner.
subroutine capture_private_arrival_prefix(m,matrix)
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_material_codec,only:encode_macropore_material_words
  use mod_soil_water_solver_contract,only:soil_water_physical_state_t
  implicit none
  type(macropore_continuation_state_t),intent(in)::m
  type(soil_water_physical_state_t),intent(in)::matrix
  integer(int64),allocatable::words(:),tuple(:)
  logical::ok
  integer::n
  if(.not.allocated(m%material_history))return
  if(m%material_history%accepted_day/=1d0+7*2d0**(-20))return
  n=matrix%active_nodes
  if(n/=2.or..not.allocated(matrix%pressure_head).or..not.allocated(matrix%water_content)) &
    error stop 'private diagnostic matrix shape'
  call encode_macropore_material_words(m,words,ok)
  if(.not.ok)error stop 'private diagnostic native macro encoding'
  tuple=[int(n,int64),transfer(matrix%ponding_depth,0_int64),transfer(matrix%groundwater_level,0_int64), &
    transfer(matrix%pressure_head,[0_int64],n),transfer(matrix%water_content,[0_int64],n)]
  call save('private-half-macro.bin',words)
  call save('private-half-matrix.bin',tuple)
contains
  subroutine save(path,packet)
    character(*),intent(in)::path
    integer(int64),intent(in)::packet(:)
    integer(int64),allocatable::previous(:)
    logical::exists
    integer::unit,bytes
    inquire(file=path,exist=exists)
    if(exists)then
      inquire(file=path,size=bytes)
      if(bytes/=8*size(packet))error stop 'private snapshot repeated size differs'
      allocate(previous(size(packet)))
      open(newunit=unit,file=path,status='old',access='stream',form='unformatted',action='read')
      read(unit)previous;close(unit)
      if(any(previous/=packet))error stop 'private snapshot repeated bytes differ'
    else
      open(newunit=unit,file=path,status='new',access='stream',form='unformatted',action='write')
      write(unit)packet;close(unit)
    endif
  end subroutine
end subroutine
