! C ABI to the actual archived MOD_MvG body, linked with the original donor pool.
subroutine science03_soil_init() bind(C)
  use MOD_MvG
  use MOD_grid, only: numnod,layer
  use MOD_swap_base, only: swhyst,swfrost,swmacro
  use variables, only: indeks,fhyst,fluseksatexm
  implicit none
  real(8) :: pars(8,8)
  integer :: i
  ! ORES OSAT ALFA NPAR LEXP KSATFIT KSATEXM H_ENPR from pristine macro swap.swp.
  pars(:,1)=[.055d0,.405d0,.0289d0,1.0930d0,-10.502d0,1d0,1d0,-10d0]
  pars(:,2)=[.055d0,.405d0,.0289d0,1.0930d0,-10.502d0,3.08d0,3.08d0,-10d0]
  pars(:,3)=[.100d0,.393d0,.0075d0,1.1080d0,-14.455d0,.17d0,.17d0,-10d0]
  pars(:,4)=[.010d0,.395d0,.0172d0,1.0925d0,-5.819d0,1.63d0,1.63d0,-10d0]
  pars(:,5)=[0d0,.444d0,.0117d0,1.0735d0,-.254d0,2.51d0,2.51d0,-10d0]
  pars(:,6)=[.005d0,.442d0,.0078d0,1.0870d0,-7.713d0,1.25d0,1.25d0,-10d0]
  pars(:,7)=[.010d0,.525d0,.0050d0,1.0800d0,-7.465d0,1.37d0,1.37d0,-10d0]
  pars(:,8)=[.010d0,.525d0,.0050d0,1.0800d0,-7.465d0,10d0,10d0,-10d0]
  numnod=8;swsophy=0;sw_use_elas=0;fl_use_tables=.false.;fl_use_kh_power=.false.
  swhyst=0;swfrost=0;swmacro=1;cofgen=0
  do i=1,8
    layer(i)=i;indeks(i)=-1;fhyst(i)=1;fluseksatexm(i)=.false.;iHWCKmodel(i)=1
    cofgen(1:4,i)=[pars(1,i),pars(2,i),pars(6,i),pars(3,i)]
    cofgen(5:12,i)=[pars(5,i),pars(4,i),1d0-1d0/pars(4,i),pars(3,i),pars(8,i),pars(7,i),0d0,0d0]
  enddo
  call set_cofgen_pointers
  call calc_cofgen_extra(8)
end subroutine

subroutine science03_soil_coefficients(node,values) bind(C)
  use iso_c_binding
  use MOD_MvG, only: cofgen
  implicit none
  integer(c_int),value :: node
  real(c_double),intent(out) :: values(42)
  values=cofgen(1:42,node)
end subroutine

subroutine science03_soil_eval(node,head,theta,conductivity,capacity) bind(C)
  use iso_c_binding
  use MOD_MvG, only: watcon,hconduc,moiscap
  implicit none
  integer(c_int),value :: node
  real(c_double),value :: head
  real(c_double),intent(out) :: theta,conductivity,capacity
  theta=watcon(node,head)
  conductivity=hconduc(node,head,theta,10d0)
  capacity=moiscap(node,head)
end subroutine
