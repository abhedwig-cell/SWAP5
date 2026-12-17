program winter_overflow_default_driver
 use iso_fortran_env,only:real64
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_dynamic_top_boundary_provider
 implicit none
 type(soil_water_parameter_set_t)::g
 type(b110_default_mvg_parameters_t)::hp
 type(b110_dynamic_top_boundary_request_t)::r
 type(b110_dynamic_top_boundary_result_t)::a
 real(real64)::cof(24,1),balance
 real(real64),parameter::exponents(4)=[.5d0,1d0,1.7d0,2d0],heads(3)=[0d0,.5d0,52.068396781847753d0]
 integer::i,j
 g%active_nodes=1;g%dz=[1d0];g%node_distance=[.5d0];g%z=[-.5d0]
 cof=0;cof(1,1)=.032d0;cof(2,1)=.423d0;cof(3,1)=.89265579844686371d0
 cof(4,1)=.0135d0;cof(5,1)=.365d0;cof(6,1)=1.455d0;cof(7,1)=1-1/cof(6,1)
 cof(8,1)=cof(4,1);cof(10,1)=cof(3,1);cof(11,1)=.999d0;cof(12,1)=.99d0*cof(3,1)
 cof(22,1)=-1d6;cof(23,1)=1d-12
 call initialize_b110_default_mvg_parameters(hp,cof)
 r%conductivity_mean_method=1;r%water_content_top=.423d0;r%step_duration_day=900d0/86400
 r%precipitation_rate_cm_per_day=2.3594066036740893d0;r%ponding_max_cm=.2d0
 r%fixed_top_node_conductivity_cm_per_day=.19d0;r%runoff_resistance_day=.01d0
 do i=1,size(exponents)
  r%runoff_exponent=exponents(i)
  do j=1,size(heads)
   r%pressure_head_top_cm=heads(j)
   call evaluate_b110_dynamic_top_boundary(g,hp,r,a)
   if(a%status/=B110_DYN_TOP_AVAILABLE)error stop 'legacy default path refused'
   balance=a%candidate_ponding_depth_cm-(r%precipitation_rate_cm_per_day+a%actual_top_flux_cm_per_day)*r%step_duration_day+a%runoff_depth_cm
   if(abs(balance)>1d-12.or.a%runoff_depth_cm<0)error stop 'legacy default mass balance'
   write(*,'(a,8(1x,es25.17e3),1x,a)')'DEFAULT_RUNOFF',exponents(i),heads(j),a%actual_top_flux_cm_per_day, &
    a%surface_head_cm,a%runoff_depth_cm,a%surface_head_dpressure_head_top,a%surface_face_conductivity_cm_per_day,balance,trim(a%route)
  enddo
 enddo
 print *,'B2_DEFAULT_RUNOFF_RATE_LAWS=PASS'
end program
