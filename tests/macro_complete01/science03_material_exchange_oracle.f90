program material_exchange_oracle
  use,intrinsic::iso_fortran_env,only:real64,real128
  implicit none
  integer,parameter::qp=real128
  real(qp)::soil(12,2),P(2,2),C(2,2),W(2,2),head(2,2),selected(2,2),phi_sum(2,2),darcy_sum(2,2)
  real(qp)::day,y,weight,wet_birth,activation,birthT,delta,denom,phi,darcy,age,wall,fac
  real(real64)::input_day,input_soil(12),input_geometry(8),input_point(5)
  integer::nd,n,np,ic,id,i,phi_wins,darcy_wins
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old',action='read')
  read(10,*)nd,n,np;read(10,*)input_day;day=real(input_day,qp)
  if(nd/=2.or.n/=2.or.np/=12)error stop 'oracle declared dimensions'
  do ic=1,n
    read(10,*)input_soil;soil(:,ic)=real(input_soil,qp)
    read(10,*)input_geometry
    P(:,ic)=real(input_geometry(1:2),qp);C(:,ic)=real(input_geometry(3:4),qp)
    W(:,ic)=real(input_geometry(5:6),qp);head(:,ic)=real(input_geometry(7:8),qp)
  enddo
  selected=0;phi_sum=0;darcy_sum=0;phi_wins=0;darcy_wins=0
  do i=1,np
    ! Decode round-tripping native real64 input, then promote exactly. The
    ! independent arithmetic must see the actual binary candidate, not an
    ! adjacent decimal surrogate of a large absolute activation time.
    read(10,*)id,ic,input_point
    y=real(input_point(1),qp);weight=real(input_point(2),qp);wet_birth=real(input_point(3),qp)
    activation=real(input_point(4),qp);birthT=real(input_point(5),qp)
    age=day-activation;denom=soil(4,ic)-soil(5,ic)
    delta=soil(4,ic)-soil(3,ic)+soil(12,ic)-birthT
    wall=P(id,ic)*sqrt(1-sum(C(:,ic))/soil(1,ic))*4/soil(2,ic)
    phi=wall*soil(9,ic)/2*(delta/denom)**soil(10,ic)/sqrt(age)
    fac=1-(1-soil(11,ic))*((soil(4,ic)-soil(3,ic))/denom)**soil(10,ic)
    darcy=(head(id,ic)-soil(6,ic)-y)*soil(7,ic)*fac*soil(8,ic)*8*P(id,ic)/soil(2,ic)**2
    if(phi>=darcy)then
      selected(id,ic)=selected(id,ic)+weight*phi;phi_wins=phi_wins+1
    else
      selected(id,ic)=selected(id,ic)+weight*darcy;darcy_wins=darcy_wins+1
    endif
    phi_sum(id,ic)=phi_sum(id,ic)+weight*phi;darcy_sum(id,ic)=darcy_sum(id,ic)+weight*darcy
  enddo
  close(10)
  write(*,'(2I6,*(ES45.34E4,1X))')phi_wins,darcy_wins,selected,phi_sum,darcy_sum
end program
