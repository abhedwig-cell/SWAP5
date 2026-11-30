program tspack_minimum_workspace
  use TSPACK, only: TSPBI
  use iso_fortran_env, only: int64
  implicit none
  integer,parameter::n=4
  real(8)::x(n)=[0d0,1d0,2d0,3d0],y(n)=[0d0,1d0,-1d0,0d0]
  real(8)::bounds(5,n),large(100),small(9),a(n),b(n),sa(n),sb(n),saved_y(n)
  integer::flags_a(n),flags_b(n),ier_a,ier_b,mode,minimum
  logical::periodic
  bounds(1,:)=1.1d30;bounds(2,:)=-1.1d30
  bounds(3,:)=1.1d30;bounds(4,:)=-1.1d30;bounds(5,:)=0d0
  saved_y=y
  do mode=0,1
    periodic=mode==1
    minimum=(2+mode)*(n-1)
    a=0d0;b=0d0;sa=0d0;sb=0d0;large=0d0;small=0d0
    call TSPBI(n,x,y,2,2,periodic,bounds,1d30,100,large,a,sa,flags_a,ier_a)
    call TSPBI(n,x,y,2,2,periodic,bounds,1d30,minimum,small(1:minimum),b,sb,flags_b,ier_b)
    if(ier_a<0.or.ier_b/=ier_a)error stop 'Legal minimum workspace refused'
    if(any(transfer(a,[0_int64,0_int64,0_int64,0_int64])/= &
           transfer(b,[0_int64,0_int64,0_int64,0_int64])))error stop 'Minimum workspace derivative differs'
    if(any(transfer(sa(1:n-1),[0_int64,0_int64,0_int64])/= &
           transfer(sb(1:n-1),[0_int64,0_int64,0_int64])))error stop 'Minimum workspace tension differs'
    if(any(flags_a(1:n-1)/=flags_b(1:n-1)).or.any(y/=saved_y))error stop 'Input or constraint flags changed'
    call TSPBI(n,x,y,2,2,periodic,bounds,1d30,minimum-1,small(1:minimum-1),b,sb,flags_b,ier_b)
    if(ier_b/=-2)error stop 'Insufficient workspace not refused'
    write(*,'(a,3(1x,i0))')'TSPACK_MINIMUM_WORKSPACE_EXACT_AND_SHORT_REFUSED',mode,minimum,ier_a
  end do
end program
