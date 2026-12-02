program saturated_partition_probe
  use,intrinsic::iso_fortran_env,only:real64
  use mod_macropore_signed_saturated_exchange,only:evaluate_signed_saturated_exchange
  use mod_ppa_wu05a6_saturated_exchange_rate,only:saturated_exchange_request_t,saturated_exchange_result_t, &
    evaluate_saturated_exchange
  implicit none
  integer::n,i,j,law
  real(real64)::height,rate,total,wet,hp,h,hydrostatic
  logical::ok
  character(32)::mode
  type(saturated_exchange_request_t)::legacy
  type(saturated_exchange_result_t)::legacy_result
  call get_command_argument(1,mode)
  do law=0,1
    n=1
    do i=1,5
      height=2d0/n
      if(trim(mode)=='zone')then
        call evaluate_signed_saturated_exchange(.3d0,0d0,height,0d0,10d0,1.5d0,1d0,.12d0*height,law,rate,ok,2d0)
      else
        call evaluate_signed_saturated_exchange(.3d0,0d0,height,0d0,10d0,1.5d0,1d0,.12d0*height,law,rate,ok)
      endif
      if(.not.ok)error stop 'physical dry partition refused'
      total=n*rate
      write(*,'(A,2I6,2ES27.17)')'DRY_PARTITION ',law,n,rate,total
      legacy=saturated_exchange_request_t()
      legacy%num_domains=1;legacy%num_nodes=n;legacy%matrix_top_saturated_node=1
      legacy%matrix_bottom_saturated_node=n;legacy%matrix_partial_top_active=.false.
      legacy%swsep=law;legacy%step_duration=1;legacy%shape_factor=1.5d0;legacy%matrix_level=0
      legacy%bottom_domain=[n];legacy%top_macro_saturated_node=[n];legacy%macro_saturated_fraction=[0d0]
      legacy%macro_reference_level=[-2d0];legacy%z=[(-(j-.5d0)*height,j=1,n)]
      legacy%dz=[(height,j=1,n)];legacy%matrix_head=[(.3d0,j=1,n)]
      legacy%ksat_horizontal=[(1d0,j=1,n)];legacy%diameter=[(10d0,j=1,n)]
      allocate(legacy%domain_fraction(1,n),legacy%cdarcy(1,n));legacy%domain_fraction=1;legacy%cdarcy=.12d0*height
      call evaluate_saturated_exchange(legacy,legacy_result)
      if(.not.legacy_result%valid)error stop 'real original typed process refused'
      write(*,'(A,2I6,ES27.17)')'LEGACY_PARTITION ',law,n,sum(legacy_result%qexc_to_matrix_rate_cm_per_day)
      n=2*n
    enddo
  enddo
  if(trim(mode)/='zone')stop
  do law=0,1
    n=2
    do i=1,5
      height=2d0/n;total=0;hydrostatic=0
      do j=1,n
        hp=-.2d0+j*height;wet=max(0d0,min(height,hp));h=.3d0+(j-.5d0)*height
        call evaluate_signed_saturated_exchange(h,hp,height,wet,10d0,1.5d0,1d0,.12d0*height,law,rate,ok,.2d0)
        if(.not.ok)error stop 'partial physical zone refused'
        total=total+rate
        hp=j*height;h=(j-.5d0)*height
        call evaluate_signed_saturated_exchange(h,hp,height,height,10d0,1.5d0,1d0,.12d0*height,law,rate,ok,0d0)
        if(.not.ok)error stop 'hydrostatic wall refused'
        hydrostatic=max(hydrostatic,abs(rate))
      enddo
      write(*,'(A,2I6,2ES27.17)')'MANUFACTURED_PARTITION ',law,n,total,hydrostatic
      n=2*n
    enddo
  enddo
  call evaluate_signed_saturated_exchange(.3d0,0d0,2d0,0d0,10d0,1.5d0,1d0,.24d0,1,rate,ok,1d0)
  if(ok)error stop 'shorter than physical segment zone accepted'
  print '(A)','PHYSICAL_ZONE_GUARDS_PASS'
end program
