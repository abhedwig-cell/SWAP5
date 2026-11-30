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
  public::hybrid_tabular_output_checkpoint
contains
  subroutine hybrid_tabular_output_checkpoint(unit,restoring)
    integer,intent(in)::unit
    logical,intent(in)::restoring
    integer::expected(10),header(10),witness(10),node,n,file_n,mirror_n,ios
    real(8)::values(3,matab),mirror(3,matab)
    if(numnod<1.or.numnod>macp.or.swmacro/=0.or.swsolu/=1.or.swhyst/=0.or. &
       swdra/=1.or.swsophy/=1.or.swkimpl/=1.or.swkmean<1.or.swkmean>6.or.swbotb/=6) &
      error stop 'Foreign original implicit tabular output domain'
    if(.not.allocated(numtab).or..not.allocated(sptab)) &
      error stop 'Uninitialized original tabular input witness'
    expected=[1,numnod,swmacro,swsolu,swhyst,swdra,swsophy,swkimpl,swkmean,swbotb]
    if(restoring)then
      read(unit,iostat=ios)header,witness
      if(ios/=0)error stop 'Incomplete original tabular output domain'
      if(any(header/=witness).or.any(header/=expected)) &
        error stop 'Foreign original tabular output domain witness'
    else
      write(unit)expected,expected
    end if
    do node=1,numnod
      n=numtab(node)
      if(n<1.or.n>matab)error stop 'Invalid initialized original table shape'
      if(.not.all(ieee_is_finite(sptab(1:3,node,1:n)))) &
        error stop 'Nonfinite initialized original tabular inputs'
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
               transfer(sptab(1:3,node,1:n),[0_int64],3*n))) &
          error stop 'Foreign original table input witness'
      else
        write(unit)n,n
        write(unit)sptab(1:3,node,1:n),sptab(1:3,node,1:n)
      end if
    end do
  end subroutine
end module
