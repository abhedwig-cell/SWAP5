program phase_order_probe
  use,intrinsic::iso_fortran_env,only:real64
  use mod_b110_default_mvg_provider
  use mod_macropore_signed_saturated_exchange
  use mod_macropore_constitutive_phase
  implicit none
  type(b110_default_mvg_parameters_t),target::par
  type(b110_default_mvg_provider_t)::hyd
  type(constitutive_phase_evidence_t)::phase,refused
  real(real64)::coeff(42),theta(1),k(1),cap(1),dk(1),base_theta(1),inc0(1),incleft(1),incbase(1)
  real(real64)::lo,hi,mid,a,ab,deficit,lower0,lower1,projected,initial_row,check,conductance
  integer::i,work,negative_work
  logical::ok
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old');read(10,*)coeff;close(10)
  call initialize_b110_default_mvg_parameters(par,spread(coeff,2,1))
  call bind_b110_default_mvg_provider(hyd,par,2d0**(-20))
  call hyd%evaluate([-.5d0],base_theta,k,cap,dk);work=1
  a=par%cofgen(41,1);ab=par%cofgen(42,1)
  lo=-1d-10;hi=0
  call hyd%evaluate([lo],theta,k,cap,dk);work=work+1
  if(theta(1)>=par%cofgen(2,1))error stop 'lower plateau bracket'
  do i=1,64
    if(nearest(lo,1d0)==hi)exit
    mid=lo+(hi-lo)/2
    if(mid==lo.or.mid==hi)exit
    call hyd%evaluate([mid],theta,k,cap,dk);work=work+1
    if(theta(1)<par%cofgen(2,1))then
      lo=mid
    else
      hi=mid
    endif
  enddo
  if(i>64.or.nearest(lo,1d0)/=hi.or.hi>=0)error stop 'native adjacent plateau boundary'
  call hyd%evaluate([lo],theta,k,cap,dk);work=work+1
  if(theta(1)>=par%cofgen(2,1))error stop 'lower native value'
  write(*,'(A,3ES27.17)')'PHASE_PLATEAU_LOWER ',lo,theta,k
  call hyd%evaluate([hi],theta,k,cap,dk);work=work+1
  if(theta(1)/=par%cofgen(2,1))error stop 'upper native value'
  deficit=-ab*hi/(1+a*hi)
  if(deficit<=0)error stop 'strict physical left deficit'
  call hyd%evaluate_water_content_increment([hi],[-.5d0],theta,base_theta,incleft);work=work+1
  write(*,'(A,5ES27.17)')'PHASE_PLATEAU_UPPER ',hi,theta,k,deficit,incleft
  call hyd%evaluate([0d0],theta,k,cap,dk);work=work+1
  call hyd%evaluate_water_content_increment([0d0],[-.5d0],theta,base_theta,inc0);work=work+1
  call hyd%evaluate_water_content_increment([hi],[0d0],theta,theta,incbase);work=work+1
  write(*,'(A,5ES27.17)')'PHASE_NATIVE_TUPLES ',a,ab,par%cofgen(2,1),base_theta,inc0
  write(*,'(A,2ES27.17)')'PHASE_CORNER_INCREMENT_DIFFERENCE ',incleft-inc0,incbase
  call hyd%evaluate([-1d-20],theta,k,cap,dk);work=work+1
  call hyd%evaluate_water_content_increment([-1d-20],[-.5d0],theta,base_theta,incleft);work=work+1
  write(*,'(A,3ES27.17)')'PHASE_NEAR_CORNER ',theta,incleft,incleft-inc0
  call evaluate_constitutive_phase(hyd,[-1d-20],theta,phase)
  if(.not.phase%valid.or.phase%phase(1)/=MACRO_PHASE_UNSATURATED.or.phase%positive_deficit(1)<=0.or. &
    phase%stored_deficit(1)/=0)error stop 'native rounded-theta phase classification'
  call evaluate_constitutive_phase(hyd,[-1d-20],theta,refused,phase%work_used-1)
  if(refused%valid.or.refused%status/=2.or.allocated(refused%phase))error stop 'phase budget refusal'
  negative_work=refused%work_used
  call evaluate_constitutive_phase(hyd,[-1d-20],[nearest(theta(1),-1d0)],refused)
  if(refused%valid.or.allocated(refused%phase))error stop 'foreign stored theta classified'
  negative_work=negative_work+refused%work_used
  work=work+phase%work_used
  write(*,'(A,2I8,2ES27.17)')'PHASE_CLASSIFIER_LEFT ',phase%work_used,phase%phase,phase%positive_deficit,phase%stored_deficit
  call evaluate_constitutive_phase(hyd,[0d0],theta,phase)
  if(.not.phase%valid.or.phase%phase(1)/=MACRO_PHASE_BOUNDARY)error stop 'zero pressure boundary'
  work=work+phase%work_used
  call evaluate_constitutive_phase(hyd,[.5d0],theta,phase)
  if(.not.phase%valid.or.phase%phase(1)/=MACRO_PHASE_SATURATED)error stop 'positive pressure saturation'
  work=work+phase%work_used
  ! Existing original two-cell fixture and native signed Youngs source.
  ! This is an independent initial algebraic discriminator, not a proposal.
  conductance=.95d0*k(1)
  call evaluate_signed_saturated_exchange(.5d0,1.8d0,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,initial_row,ok)
  if(.not.ok)error stop 'initial signed lower source'
  call evaluate_signed_saturated_exchange(0d0,1.8d0,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,lower0,ok)
  if(.not.ok)error stop 'lower affine intercept'
  call evaluate_signed_saturated_exchange(1d0,1.8d0,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,lower1,ok)
  if(.not.ok)error stop 'lower affine slope'
  projected=(conductance*.5d0+lower0)/(conductance+(lower0-lower1))
  call evaluate_signed_saturated_exchange(projected,1.8d0,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,check,ok)
  work=work+5
  check=-conductance*(projected+.5d0-1)+check
  if(.not.ok.or.abs(check)>2d-15.or.projected<=0)error stop 'algebraic initial projection'
  write(*,'(A,3ES27.17)')'PHASE_INITIAL_SAT_PRESSURE ',initial_row,projected,check
  write(*,'(A,2I8)')'PHASE_NATIVE_WORK ',work,i
  write(*,'(A,2I8)')'PHASE_INDEPENDENT_CONTROLS_AND_TOTAL_WORK ',negative_work,work+negative_work
  write(*,'(A)')'PHASE_STORED_THETA_IS_NOT_A_PHASE_CERTIFICATE_NO_HOST_ADMISSION'
end program
