program hydraulic_wall_component
  use,intrinsic::iso_fortran_env,only:real64
  use mod_macropore_hydraulic_wall_exchange
  implicit none
  type(hydraulic_wall_request_t)::q
  type(hydraulic_wall_result_t)::r
  integer::u,n,j
  real(real64)::history_contact
  open(newunit=u,file='cases.dat',status='old',action='read')
  read(u,*)n
  do j=1,n
    read(u,*)q%matrix_head,q%cell_elevation,q%cell_thickness,q%macro_level, &
      q%wet_conductance,q%dry_conductance,q%unsaturated_mobility,q%mobility_dhead, &
      q%full_wall_sorptivity_rate,q%sorptivity_dhead,q%flow_reduction
    call evaluate_hydraulic_wall_exchange(q,r)
    if(r%valid)then
      history_contact=hydraulic_unsaturated_wall_fraction(q%matrix_head,q%cell_elevation,q%cell_thickness,q%macro_level)
      if(abs(history_contact-r%unsaturated_wet_fraction)>8d0*epsilon(1d0))error stop 'history and rate contact mismatch'
    endif
    write(*,'(a,i0,7(1x,es25.17),2(1x,l1))')'WALL_COMPONENT ',j, &
      r%to_matrix_rate,r%to_macro_rate,r%to_matrix_dhead,r%to_macro_dhead, &
      r%wet_fraction,r%unsaturated_wet_fraction,r%unsaturated_fraction_dhead,r%sorptivity_selected,r%valid
  enddo
  close(u)
end program
