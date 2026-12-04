program science03_endpoint_root_probe
  use,intrinsic::iso_fortran_env,only:real128
  use mod_macropore_reference_disc
  use mod_macropore_reference_endpoint_root
  implicit none
  type(reference_disc_t)::U,X,width,q(2),den(2,2),root
  real(real128)::values(10),a,r,lo,hi
  integer::i,j,k,n,mult,side
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old',action='read');read(10,*)n
  do i=1,n
    read(10,*)side,mult,values
    lo=values(1);hi=values(2);a=values(3);r=values(4)
    U=reference_disc(a,r+128*epsilon(1._real128)*max(abs(a),r));width=bounded(hi)-bounded(lo)
    if(a<=.5_real128)then
      X=bounded(lo)+width*small(U)
    else
      X=bounded(hi)-width*small(1._real128-U)
    endif
    do j=1,2
      q(j)=bounded(values(4+j))
      do k=1,2
        den(j,k)=bounded(values(6+j+2*(k-1)))
      enddo
    enddo
    root=reference_disc_endpoint_root(U,X,width,q,den,side==1,mult)
    if(.not.root%valid)stop 1
    write(*,'(a,1x,i0,2(1x,es46.36e4))')'ENDPOINT_ROOT',i,root%c,root%r
    root=reference_disc_endpoint_root(U,X,width,q,den,side==1,0)
    if(root%valid)stop 2
    den(1,1)=reference_disc(0._real128);den(2,1)=reference_disc(0._real128)
    root=reference_disc_endpoint_root(U,X,width,q,den,side==1,mult)
    if(root%valid)stop 3
  enddo
  close(10)
  write(*,'(a)')'ENDPOINT_ROOT_INVALID_MULTIPLICITY_AND_POLE_REFUSED'
contains
  function bounded(v) result(d)
    real(real128),intent(in)::v
    type(reference_disc_t)::d
    d=reference_disc(v,128*epsilon(1._real128)*abs(v))
  end function
  function small(V) result(d)
    type(reference_disc_t),intent(in)::V
    type(reference_disc_t)::d
    d=V*V*V*V*(35._real128+V*(-84._real128+V*(70._real128-20._real128*V)))
  end function
end program
