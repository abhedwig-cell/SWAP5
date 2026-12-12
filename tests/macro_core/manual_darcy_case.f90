program manual_darcy_case
  use,intrinsic::iso_fortran_env,only:real64
  use mod_ppa_wu05a6_unsat_absorption_rate
  implicit none
  type(unsat_absorption_request_t)::r,control
  type(unsat_absorption_result_t)::q,qp,qm,source
  real(real64),parameter::heads(7)=[-40d0,-10.01d0,-10.00000002d0,-10d0,-9.9999d0,-5d0,-1d0]
  real(real64)::head,expected,sf,c=.001d0,derivative,dh,fd,largest_error
  real(real64)::rows(7,4)
  integer::i,j,u
  logical::ok
  character(1024)::output
  call get_command_argument(1,output)
  r%sorptivity%num_domains=1;r%sorptivity%num_nodes=2;r%sorptivity%top_node=1
  r%sorptivity%matrix_top_saturated_node=3;r%sorptivity%step_duration=.01d0
  r%sorptivity%bottom_domain=[2];r%sorptivity%top_water_node=[1]
  r%sorptivity%theta=[.3d0,.3d0];r%sorptivity%theta_s=[.4d0,.4d0];r%sorptivity%theta_r=[.05d0,.05d0]
  r%sorptivity%dz=[1d0,1d0];r%sorptivity%diameter=[2d0,2d0];r%sorptivity%wall_correction=[1d0,1d0]
  r%sorptivity%sorptivity_max=[0d0,0d0];r%sorptivity%sorptivity_alpha=[1.4d0,1.4d0]
  r%sorptivity%domain_fraction=reshape([.1d0,.1d0],[1,2]);r%sorptivity%wet_fraction=reshape([1d0,1d0],[1,2])
  r%sorptivity%history_sorptivity=reshape([0d0,0d0],[1,2]);r%sorptivity%history_theta_ref=reshape([.4d0,.4d0],[1,2])
  r%sorptivity%history_absorption_time=reshape([.01d0,.01d0],[1,2])
  r%pressure_head=[-20d0,-10d0];r%elevation=[-.5d0,-1.5d0];r%conductivity=[.25d0,.25d0]
  r%entry_head=[-10d0,-10d0];r%groundwater_level_domain=[0d0];r%sorp_fac_parallel=[.4d0,.4d0]
  r%entry_head_gate=.false.;call require(r%valid(),'manual profile valid')
  largest_error=0d0
  do i=1,size(heads)
    head=heads(i);call state_at(head)
    call evaluate_unsat_absorption(r,q);call require(q%valid,'manual rate available')
    sf=.4d0+.6d0*(1d0-((.4d0-(.3d0+c*(head+10d0)))/.35d0)**1.4d0)
    expected=8d0*.1d0*.25d0/4d0*(1.5d0-head)*sf
    call require(abs(q%selected_rate_cm_per_day(1,2)-expected)<1d-14,'independent Darcy formula')
    call evaluate_unsat_darcy_dqdh(r,1,2,c,q%selected_rate_cm_per_day(1,2),derivative,ok)
    call require(ok,'manual fixed-K/mobility tangent')
    do j=1,2
      dh=1d-3/real(10**(j-1),real64)
      call state_at(head+dh);call evaluate_unsat_absorption(r,qp)
      call state_at(head-dh);call evaluate_unsat_absorption(r,qm)
      fd=(qp%selected_rate_cm_per_day(1,2)-qm%selected_rate_cm_per_day(1,2))/(2d0*dh)
      largest_error=max(largest_error,abs(fd-derivative))
      call require(abs(fd-derivative)<1d-8,'two-scale independent finite difference')
    enddo
    call state_at(head);control=r;control%entry_head_gate=.true.;call evaluate_unsat_absorption(control,source)
    if(head< -10d0-1d-8)then
      call require(source%selected_rate_cm_per_day(1,2)==q%selected_rate_cm_per_day(1,2),'source below-entry preservation')
    else
      call require(source%selected_rate_cm_per_day(1,2)==0d0.and.q%selected_rate_cm_per_day(1,2)>0d0,'source cutoff negative control')
    endif
    rows(i,:)=[head,q%selected_rate_cm_per_day(1,2),source%selected_rate_cm_per_day(1,2),derivative]
  enddo
  call state_at(-9.9999d0)
  r%sorptivity%sorptivity_max=20d0;r%sorptivity%history_sorptivity=10d0;r%sorptivity%history_absorption_time=1d-4
  control=r;control%entry_head_gate=.true.
  call evaluate_unsat_absorption(r,q);call evaluate_unsat_absorption(control,source)
  call require(q%valid.and.source%valid.and.q%selected_by_sorptivity(1,2),'sorption max branch')
  call require(q%selected_amount_cm(1,2)==source%selected_amount_cm(1,2),'dominant sorption unchanged')
  r%entry_transition_width_cm=1d-4
  call require(.not.r%valid(),'no arbitrary entry smoothing in manual variant')
  call evaluate_unsat_absorption(r,q);call require(.not.q%valid,'incompatible smoothing publishes no rate')
  open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new');write(u)rows,largest_error;close(u)
  write(*,*)'MANUAL_DARCY_COMPONENT_PASS ',largest_error
contains
  subroutine state_at(h)
    real(real64),intent(in)::h
    r%pressure_head(2)=h;r%sorptivity%theta(2)=.3d0+c*(h+10d0)
  end subroutine
  subroutine require(condition,message)
    logical,intent(in)::condition
    character(*),intent(in)::message
    if(.not.condition)then;write(*,*)'MANUAL_DARCY_COMPONENT_FAIL ',message;error stop 1;endif
  end subroutine
end program
