program cap_probe
  use iso_fortran_env, only: real64
  use mod_macropore_hydraulic_wall_exchange
  use mod_ppa_wu05a6_top_inflow_limiter
  implicit none
  type(hydraulic_wall_request_t) :: q
  type(hydraulic_wall_result_t) :: r
  type(standard_inflow_limit_request_t) :: l
  type(standard_inflow_limit_result_t) :: result
  integer :: k,mode
  real(real64) :: h,dt,amount,stock,ceiling,gwl,donor,area,remaining,accepted
  ! One 10 cm cell, uniform macro area fraction 0.05, macro hydrostatic
  ! head -8 cm; a donor head of -5 cm corresponds to 0.25 cm stock.
  ! A separately supplied -8 cm global zero crossing models a nonhydrostatic
  ! pressure field; it is not inferred from this one cell.
  q%cell_elevation=-5d0;q%cell_thickness=10d0
  q%wet_conductance=0.05d0;q%dry_conductance=0.05d0
  q%macro_level=-8d0;area=0.05d0;stock=0.10d0
  l%num_domains=1;l%conservative_storage_bounds=.true.
  l%accepted_storage_cm=[stock];l%minimum_storage_cm=[0d0]
  l%potential_top_vertical_cm=[0d0];l%potential_top_lateral_cm=[0d0]
  l%potential_interflow_sat_cm=[0d0];l%potential_outflow_cm=[0d0]
  l%redistribution_capacity_cm=[0d0];l%top_domain_fraction=[1d0]
  do k=1,5
    select case(k)
    case(1);donor=-8d0;gwl=-8d0;dt=1d0
    case(2);donor=-5d0;gwl=-8d0;dt=0.001d0
    case(3);donor=-5d0;gwl=-5d0;dt=4d0
    case(4);donor=-5d0;gwl=-8d0;dt=4d0
    case(5);donor=-9d0;gwl=-9d0;dt=1d0
    end select
    q%matrix_head=donor-q%cell_elevation
    call evaluate_hydraulic_wall_exchange(q,r)
    if(.not.r%valid)error stop 1
    amount=r%to_macro_rate*dt
    l%potential_matrix_sat_cm=[amount]
    l%potential_outflow_cm=[r%to_matrix_rate*dt]
    do mode=1,3
      select case(mode)
      case(1);ceiling=area*10d0
      case(2);ceiling=area*min(10d0,max(0d0,gwl+10d0))
      case(3);ceiling=area*min(10d0,max(0d0,donor+10d0))
      end select
      l%maximum_storage_cm=[ceiling]
      call evaluate_standard_inflow_limit(l,result)
      if(.not.result%valid)error stop 2
      accepted=result%accepted_matrix_sat_cm(1)
      remaining=stock+accepted-result%outflow_fraction(1)*l%potential_outflow_cm(1)
      write(*,'(2i4,9es25.16)') k,mode,donor,gwl,dt,r%to_macro_rate,r%to_matrix_rate,ceiling,accepted,remaining,result%outflow_fraction(1)
    enddo
  enddo
end program
