program driver65
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:numnod,z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_reference_richards_legacy_binding
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_fixed_flux_top_boundary_provider
 use mod_water_energy_packet65
 implicit none
 type(soil_water_parameter_set_t),target::params
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::sources
 type(fixed_flux_top_boundary_provider_t),target::top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::w,badw,retryw
 type(soil_water_solve_request_t)::q,badq
 type(soil_water_solve_result_t)::r,badr,retried
 type(water_energy_packet65_t)::packet,refused,retry
 real(real64),target::drain(1,2),irrigation(2),roots(2)
 real(real64)::coeff(24,2),capacity(2),conductivity(2),derivative(2)
 integer::i,j,status,expected,u
 character(32)::stem
 call initialize_column_context([10d0,20d0])
 params%active_nodes=2;params%parameter_set_id=6501_int64
 params%z=z;params%dz=dz;params%node_distance=disnod(1:2)
 coeff=0
 do i=1,2
  coeff(1,i)=.02d0;coeff(2,i)=.427494d0;coeff(3,i)=31.225016d0
  coeff(4,i)=.021659d0;coeff(5,i)=.98087d0;coeff(6,i)=1.734737d0
  coeff(7,i)=1-1/coeff(6,i);coeff(8,i)=coeff(4,i);coeff(10,i)=coeff(3,i)
  coeff(11,i)=.999d0;coeff(12,i)=.99d0*coeff(3,i);coeff(22,i)=-1e6;coeff(23,i)=1e-12
 enddo
 call initialize_b110_default_mvg_parameters(hp,coeff)
 call bind_b110_default_mvg_provider(hyd,hp,1e-4_real64)
 drain=0;irrigation=0;roots=0
 call bind_b110_source_sink_provider(sources,drain,irrigation,roots)
 q%parameters=>params;q%base_state%active_nodes=2
 q%base_state%pressure_head=[-100d0,-100d0];allocate(q%base_state%water_content(2))
 call hyd%evaluate(q%base_state%pressure_head,q%base_state%water_content,conductivity,capacity,derivative)
 q%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;q%boundary%bottom_mode=2;q%boundary%bottom_flux=0
 q%base_state%groundwater_level=-200
 q%physical%macropore_active=.false.;q%numerical%max_iterations=64;q%numerical%max_backtracking=24
 q%numerical%conductivity_implicit_mode=0;q%numerical%conductivity_mean_method=1
 q%numerical%compartment_balance_tolerance=1e-10_real64;q%numerical%total_balance_tolerance=1e-10_real64
 q%numerical%head_abs_tolerance=1e-13;q%numerical%head_rel_tolerance=1e-13
 q%numerical%ponding_tolerance=1e-13;q%numerical%min_step_duration=1e-12
 q%evaluation%constitutive=>hyd;q%evaluation%source_sink=>sources;q%evaluation%top_boundary=>top
 q%step_duration=1e-4_real64
 open(newunit=u,file='actual-water65.txt',status='new')
 write(u,'(a)')'SCIENCE65_ACTUAL_TYPED_REFERENCE_TWO_CELL_SYNTHETIC_V1'
 write(u,'(a,24(es46.35e4,1x))')'COEFF1 ',coeff(:,1)
 write(u,'(a,24(es46.35e4,1x))')'COEFF2 ',coeff(:,2)
 do i=1,6
  write(stem,'(a,i0)')'step-',i
  q%boundary%top_flux=merge(-.01d0,.005d0,mod(i,2)==1)
  call solver%solve(q,w,r)
  write(*,*)'ACTUAL_REFERENCE_RESULT',i,r%status,trim(r%diagnostics%route),r%diagnostics%headcalc_calls,r%diagnostics%nonlinear_iterations
  if(allocated(w%richards%residual))write(*,'(a,2(es46.35e4,1x))')'ACTUAL_RESIDUAL ',w%richards%residual(1:2)
  if(allocated(w%state_binding%h))write(*,'(a,2(es46.35e4,1x))')'ACTUAL_HEAD ',w%state_binding%h
  if(allocated(w%richards%delta_head))write(*,'(a,2(es46.35e4,1x))')'ACTUAL_DELTA ',w%richards%delta_head(1:2)
  if(r%status/=SW_SOLVE_CONVERGED)error stop 'real Reference solve refused'
  call snapshot(trim(stem)//'-before-observer.bin',q,r,w)
  call observe_water_energy_packet65(q,r,w,packet,status)
  if(status/=0.or..not.packet%ready)then
   write(*,*)'ACTUAL_PACKET_REFUSAL',i,status
   error stop 'actual water packet refused'
  endif
  call snapshot(trim(stem)//'-after-observer.bin',q,r,w)
  call equal_files(trim(stem)//'-before-observer.bin',trim(stem)//'-after-observer.bin')
  write(u,*)'STEP',i,status,r%diagnostics%headcalc_calls,r%diagnostics%nonlinear_iterations
  write(u,'(a,es46.35e4)')'DT ',q%step_duration
  write(u,'(a,2(es46.35e4,1x))')'DZ ',packet%dz_cm
  write(u,'(a,2(es46.35e4,1x))')'H0 ',packet%head_start_cm
  write(u,'(a,2(es46.35e4,1x))')'H1 ',packet%head_end_cm
  write(u,'(a,2(es46.35e4,1x))')'W0 ',packet%theta_start
  write(u,'(a,2(es46.35e4,1x))')'W1 ',packet%theta_end
  write(u,'(a,2(es46.35e4,1x))')'BOUNDARY ',r%top_flux,r%bottom_flux
  write(u,'(a,3(es46.35e4,1x))')'KMEAN ',packet%actual_kmean_cm_day
  write(u,'(a,es46.35e4)')'GRADIENT ',packet%actual_head_gradient
  write(u,'(a,3(es46.35e4,1x))')'FACE ',packet%face_kg_m2
  write(u,'(a,2(es46.35e4,1x))')'NATIVE_RATE ',w%richards%residual(1:2)
  write(u,'(a,2(es52.35e4,1x))')'LOCAL_MASS ',packet%local_mass_kg_m2
  do j=1,6
   badr=r;badw=w
   select case(j)
   case(1);badr%status=SW_SOLVE_FAILED;expected=WE65_ROUTE
   case(2);badr%candidate_state%pressure_head(1)=badr%candidate_state%pressure_head(1)+1;expected=WE65_BINDING
   case(3);badw%state_binding%kmean(2)=badw%state_binding%kmean(2)+1;expected=WE65_MASS
   case(4)
    badr%candidate_state%water_content(1)=badr%candidate_state%water_content(1)+1e-5
    badw%state_binding%theta=badr%candidate_state%water_content;expected=WE65_MASS
   case(5);badw%richards%residual(1)=1;expected=WE65_MASS
   case(6)
    badr%candidate_state%water_content=r%candidate_state%water_content+[1e-5_real64,-.5e-5_real64]
    badw%state_binding%theta=badr%candidate_state%water_content;expected=WE65_MASS
   end select
   call observe_water_energy_packet65(q,badr,badw,refused,status)
   if(status/=expected.or.refused%ready.or.allocated(refused%face_kg_m2))error stop 'specific late refusal not enforced'
   write(u,*)'REFUSAL',j,status
   write(u,*)'BAD_RESULT_STATUS',badr%status
   write(u,'(a,2(es46.35e4,1x))')'BAD_H ',badr%candidate_state%pressure_head
   write(u,'(a,2(es46.35e4,1x))')'BAD_THETA ',badr%candidate_state%water_content
   write(u,'(a,3(es46.35e4,1x))')'BAD_KMEAN ',badw%state_binding%kmean
   write(u,'(a,2(es46.35e4,1x))')'BAD_NATIVE_RATE ',badw%richards%residual(1:2)
   call observe_water_energy_packet65(q,r,w,retry,status)
   if(status/=0.or..not.retry%ready)error stop 'immediate valid retry refused'
   if(any(transfer(packet%face_kg_m2,[0_int64],3)/=transfer(retry%face_kg_m2,[0_int64],3)))error stop 'retry face mismatch'
   if(any(packet%local_mass_kg_m2/=retry%local_mass_kg_m2))error stop 'retry local mass mismatch'
  enddo
  ! A real Newton refusal is observed, then the original request is solved again
  ! in the SAME worker. No restore of candidate/global state is supplied here.
  badq=q;badq%numerical%max_iterations=1;badq%boundary%top_flux=-20d0
  call solver%solve(badq,retryw,badr)
  if(badr%status==SW_SOLVE_CONVERGED.or.badr%diagnostics%headcalc_calls/=1)error stop 'real Newton refusal absent'
  write(u,*)'NEWTON_REFUSAL',badr%status,badr%diagnostics%headcalc_calls,badr%diagnostics%nonlinear_iterations
  call solver%solve(q,retryw,retried)
  if(retried%status/=SW_SOLVE_CONVERGED)error stop 'same worker direct retry refused'
  call observe_water_energy_packet65(q,retried,retryw,retry,status)
  if(status/=0)error stop 'same worker retry observation refused'
  if(any(transfer(r%candidate_state%pressure_head,[0_int64],2)/= &
    transfer(retried%candidate_state%pressure_head,[0_int64],2)))error stop 'same worker retry head differs'
  if(any(transfer(packet%face_kg_m2,[0_int64],3)/=transfer(retry%face_kg_m2,[0_int64],3)))error stop 'same worker retry packet differs'
  call snapshot(trim(stem)//'-after-controls.bin',q,r,w)
  call equal_files(trim(stem)//'-before-observer.bin',trim(stem)//'-after-controls.bin')
  q%base_state=r%candidate_state
 enddo
 close(u)
 print '(a)','SCIENCE65_ACTUAL_WATER_PACKET_PRODUCED_NOT_INDEPENDENTLY_QUALIFIED'
contains
 subroutine snapshot(name,a,b,c)
  character(*),intent(in)::name
  type(soil_water_solve_request_t),intent(in)::a
  type(soil_water_solve_result_t),intent(in)::b
  type(reference_richards_legacy_workspace_t),intent(in)::c
  integer::unit
  open(newunit=unit,file=name,status='replace',access='stream',form='unformatted')
  write(unit)a%base_state%pressure_head,a%base_state%water_content,a%base_state%ponding_depth,a%base_state%groundwater_level
  write(unit)b%candidate_state%pressure_head,b%candidate_state%water_content,b%top_flux,b%bottom_flux,b%status
  write(unit)c%state_binding%h,c%state_binding%theta,c%state_binding%hm1,c%state_binding%thetm1,c%state_binding%kmean
  write(unit)c%richards%head_gradient,c%richards%residual,c%richards%source,c%richards%sink
  close(unit)
 end subroutine
 subroutine equal_files(a,b)
  character(*),intent(in)::a,b
  character,allocatable::x(:),y(:)
  integer::s,t,unit
  inquire(file=a,size=s);inquire(file=b,size=t)
  if(s/=t)error stop 'selected beforeimage size differs'
  allocate(x(s),y(t));open(newunit=unit,file=a,access='stream',form='unformatted');read(unit)x;close(unit)
  open(newunit=unit,file=b,access='stream',form='unformatted');read(unit)y;close(unit)
  if(any(x/=y))error stop 'selected beforeimage bytes differ'
 end subroutine
end program
