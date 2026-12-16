module hybrid_implicit_tabular_output_domain
  use iso_fortran_env,only:int64
  use ieee_arithmetic,only:ieee_is_finite
  use MOD_arrays,only:macp,matab
  use MOD_grid,only:numnod
  use MOD_swap_base,only:swmacro,swsolu,swhyst,swdra
  use MOD_MvG,only:swsophy,numtab,sptab
  use variables,only:swkimpl,swkmean,swbotb
  implicit none
  private
  public::hybrid_tabular_output_checkpoint,hybrid_tabular_output_capture_inputs
  type::table_input
    real(8),allocatable::columns(:,:)
  end type
  type(table_input),allocatable,save::input_tables(:)
  integer,save::input_header(10)
contains
  subroutine hybrid_tabular_output_capture_inputs()
    integer::node,n,expected(10)
    if(numnod<1.or.numnod>macp.or.swmacro/=0.or.swsolu/=1.or.swhyst/=0.or. &
       swdra/=1.or.swsophy/=1.or.swkimpl/=1.or.swkmean<1.or.swkmean>6.or.swbotb/=6) &
      error stop 'Foreign original implicit tabular output domain'
    if(.not.allocated(numtab).or..not.allocated(sptab)) &
      error stop 'Uninitialized original tabular input witness'
    expected=[1,numnod,swmacro,swsolu,swhyst,swdra,swsophy,swkimpl,swkmean,swbotb]
    ! Capture initialized immutable inputs before ANY native restore. The cache
    ! is never deserialized and cannot acquire foreign checkpoint parameters.
    if(.not.allocated(input_tables))then
      allocate(input_tables(numnod))
      input_header=expected
      do node=1,numnod
        n=numtab(node)
        if(n<1.or.n>matab)error stop 'Invalid initialized original table shape'
        if(.not.all(ieee_is_finite(sptab(1:3,node,1:n)))) &
          error stop 'Nonfinite initialized original tabular inputs'
        allocate(input_tables(node)%columns(3,n))
        input_tables(node)%columns=sptab(1:3,node,1:n)
      end do
    end if
    if(any(expected/=input_header))error stop 'Changed initialized original tabular domain'
    do node=1,numnod
      n=size(input_tables(node)%columns,2)
      if(numtab(node)/=n)error stop 'Changed initialized original table shape'
      if(any(transfer(sptab(1:3,node,1:n),[0_int64],3*n)/= &
             transfer(input_tables(node)%columns,[0_int64],3*n))) &
        error stop 'Changed initialized original tabular inputs'
    end do
  end subroutine

  subroutine hybrid_tabular_output_checkpoint(unit,restoring)
    integer,intent(in)::unit
    logical,intent(in)::restoring
    integer::header(10),witness(10),node,n,file_n,mirror_n,ios
    real(8)::values(3,matab),mirror(3,matab)
    if(.not.allocated(input_tables))error stop 'Uncaptured original tabular inputs'
    call hybrid_tabular_output_capture_inputs()
    if(restoring)then
      read(unit,iostat=ios)header,witness
      if(ios/=0)error stop 'Incomplete original tabular output domain'
      if(any(header/=witness).or.any(header/=input_header)) &
        error stop 'Foreign original tabular output domain witness'
    else
      write(unit)input_header,input_header
    end if
    do node=1,numnod
      n=size(input_tables(node)%columns,2)
      ! Witness only the defined original transformed input columns. Never
      ! serialize unused sigma tails or restore input values into model state.
      if(restoring)then
        read(unit,iostat=ios)file_n,mirror_n
        if(ios/=0)error stop 'Incomplete original table count witness'
        if(file_n/=n.or.mirror_n/=n)error stop 'Foreign original table count witness'
        read(unit,iostat=ios)values(:,1:n),mirror(:,1:n)
        if(ios/=0)error stop 'Incomplete original table input witness'
        if(.not.all(ieee_is_finite(values(:,1:n))).or. &
           .not.all(ieee_is_finite(mirror(:,1:n)))) &
          error stop 'Nonfinite original table input witness'
        if(any(transfer(values(:,1:n),[0_int64],3*n)/= &
               transfer(mirror(:,1:n),[0_int64],3*n)).or. &
           any(transfer(values(:,1:n),[0_int64],3*n)/= &
               transfer(input_tables(node)%columns,[0_int64],3*n))) &
          error stop 'Foreign original table input witness'
      else
        write(unit)n,n
        write(unit)input_tables(node)%columns,input_tables(node)%columns
      end if
    end do
  end subroutine
end module
