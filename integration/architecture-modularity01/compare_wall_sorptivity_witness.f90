! Independent real-module comparison for the Biology14 hydraulic fast path.
! The baseline modules are compiled directly from their pinned Git blobs,
! with module identifiers renamed only to allow both implementations to link.
program compare_wall_sorptivity_witness
  use, intrinsic :: iso_fortran_env, only: real64, int64
  use mod_ppa_wu05a6_sorptivity_rate, only: sorptivity_rate_request_t, sorptivity_rate_result_t, &
       evaluate_sorptivity_rate, evaluate_sorptivity_theta_tangent, evaluate_sorptivity_rate_and_tangent
  use baseline_sorptivity, only: old_request_t => sorptivity_rate_request_t, &
       old_result_t => sorptivity_rate_result_t, old_rate => evaluate_sorptivity_rate, &
       old_tangent => evaluate_sorptivity_theta_tangent
  use mod_macropore_hydraulic_wall_exchange, only: hydraulic_wall_request_t, hydraulic_wall_result_t, &
       evaluate_hydraulic_wall_exchange, hydraulic_unsaturated_wall_fraction
  use baseline_wall, only: old_wall_request_t => hydraulic_wall_request_t, &
       old_wall_result_t => hydraulic_wall_result_t, old_wall => evaluate_hydraulic_wall_exchange, &
       old_fraction => hydraulic_unsaturated_wall_fraction
  implicit none
  type(sorptivity_rate_request_t) :: q
  type(old_request_t) :: qb
  type(sorptivity_rate_result_t) :: combined, separate
  type(old_result_t) :: rb
  type(hydraulic_wall_request_t) :: w
  type(old_wall_request_t) :: wb
  type(hydraulic_wall_result_t) :: wr
  type(old_wall_result_t) :: wrb
  real(real64), allocatable :: dc(:,:), ds(:,:), db(:,:)
  logical :: oc, os, ob
  integer :: k, a, b, c, d, wall_cases, valid_sorp, invalid_sorp, sorp_selected, wall_reverse
  real(real64), parameter :: heads(7)=[-4d0,-1d0,-0d0,0d0,0.5d0,1d0,4d0]
  real(real64), parameter :: levels(5)=[-4d0,-1d0,0d0,1d0,4d0]

  wall_cases=0; valid_sorp=0; invalid_sorp=0; sorp_selected=0; wall_reverse=0
  do k=1,130
    q=sorptivity_rate_request_t()
    q%num_domains=2; q%num_nodes=4
    q%top_node=1; q%swmbf=1+mod(k,2); q%matrix_top_saturated_node=5
    q%perched_active=btest(k,1); q%perched_top_node=2; q%perched_bottom_node=2
    q%step_duration=0.1d0; q%flow_reduction=1d0
    q%bottom_domain=[4,3]; q%top_water_node=[2,1]
    q%theta=[0.2d0,0.3d0,0.25d0,0.4d0]
    q%theta_s=[0.4d0,0.4d0,0.4d0,0.4d0]
    q%theta_r=[0.05d0,0.05d0,0.05d0,0.05d0]
    q%dz=[1d0,2d0,3d0,4d0]; q%diameter=[2d0,2d0,2d0,2d0]
    q%wall_correction=[1d0,0.7d0,0.2d0,0d0]
    q%sorptivity_max=[1d0,2d0,3d0,4d0]; q%sorptivity_alpha=[1d0,0.7d0,2d0,1.3d0]
    q%domain_fraction=reshape([0.1d0,0.2d0,0.1d0,0.2d0,0.1d0,0.2d0,0.1d0,0.2d0],[2,4])
    q%wet_fraction=reshape([0.3d0,0.7d0,1d0,0.5d0,1d0,0d0,1d0,1d0],[2,4])
    q%history_sorptivity=reshape([1d0,2d0,3d0,4d0,1d0,2d0,3d0,4d0],[2,4])
    q%history_theta_ref=reshape([0.4d0,0.35d0,0.4d0,0.35d0,0.4d0,0.35d0,0.4d0,0.35d0],[2,4])
    q%history_absorption_time=reshape([0d0,0.1d0,0d0,0.1d0,0d0,0.1d0,0d0,0.1d0],[2,4])
    if(btest(k,2)) q%theta(3)=q%theta_s(3)-0.5d-8
    if(btest(k,3)) q%sorptivity_max=q%sorptivity_max*1d8
    if(btest(k,4)) q%flow_reduction=0d0
    if(btest(k,5)) q%matrix_top_saturated_node=3
    if(btest(k,6)) q%history_theta_ref(2,2)=q%theta(2)
    if(k==129) q%step_duration=0d0
    if(k==130) deallocate(q%diameter)
    call copy_request(q,qb)
    call old_rate(qb,rb)
    call old_tangent(qb,rb,db,ob)
    call evaluate_sorptivity_rate_and_tangent(q,combined,dc,oc)
    call evaluate_sorptivity_rate(q,separate)
    call evaluate_sorptivity_theta_tangent(q,separate,ds,os)
    if((ob.neqv.oc).or.(os.neqv.oc)) error stop 'tangent status differs'
    if((rb%valid.neqv.combined%valid).or.(separate%valid.neqv.combined%valid)) error stop 'rate validity differs'
    if(.not.combined%valid) then
      invalid_sorp=invalid_sorp+1
      if(allocated(dc).or.allocated(ds).or.allocated(db)) error stop 'invalid tangent allocation'
      cycle
    endif
    if(.not.oc) error stop 'valid request did not produce tangent'
    valid_sorp=valid_sorp+1
    call same_matrix(rb%amount_cm,combined%amount_cm,'baseline amount')
    call same_matrix(rb%rate_cm_per_day,combined%rate_cm_per_day,'baseline rate')
    call same_matrix(rb%seed_sorptivity,combined%seed_sorptivity,'baseline seed sorptivity')
    call same_matrix(rb%seed_theta_ref,combined%seed_theta_ref,'baseline seed theta')
    call same_matrix(db,dc,'baseline tangent')
    if(any(rb%end_event.neqv.combined%end_event)) error stop 'baseline end event'
    call same_matrix(separate%amount_cm,combined%amount_cm,'separate amount')
    call same_matrix(separate%rate_cm_per_day,combined%rate_cm_per_day,'separate rate')
    call same_matrix(separate%seed_sorptivity,combined%seed_sorptivity,'separate seed sorptivity')
    call same_matrix(separate%seed_theta_ref,combined%seed_theta_ref,'separate seed theta')
    call same_matrix(ds,dc,'separate tangent')
    if(any(separate%end_event.neqv.combined%end_event)) error stop 'separate end event'
  enddo
  if(valid_sorp/=128.or.invalid_sorp/=2) error stop 'sorptivity coverage'

  do a=1,size(heads)
    do b=1,size(levels)
      do c=0,3
        do d=0,1
          w=hydraulic_wall_request_t()
          w%matrix_head=heads(a); w%cell_elevation=0d0; w%cell_thickness=2d0
          w%macro_level=levels(b); w%wet_conductance=0.4d0; w%dry_conductance=0.8d0
          w%unsaturated_mobility=0.25d0; w%mobility_dhead=0.07d0
          w%full_wall_sorptivity_rate=real(c,real64); w%sorptivity_dhead=-0.08d0
          w%flow_reduction=real(d,real64)
          call copy_wall(w,wb)
          call evaluate_hydraulic_wall_exchange(w,wr)
          call old_wall(wb,wrb)
          call compare_wall()
          if(.not.wr%valid) error stop 'valid wall case refused'
          if(wr%sorptivity_selected) sorp_selected=sorp_selected+1
          if(wr%to_macro_rate>0d0) wall_reverse=wall_reverse+1
          wall_cases=wall_cases+1
        enddo
      enddo
    enddo
  enddo
  ! Fail-closed result initialization after a successful call, using same result object.
  w%cell_thickness=0d0
  call copy_wall(w,wb); call evaluate_hydraulic_wall_exchange(w,wr); call old_wall(wb,wrb)
  call compare_wall()
  if(wr%valid) error stop 'invalid wall accepted'
  if(wall_cases/=280.or.sorp_selected==0.or.wall_reverse==0) error stop 'wall coverage'
  print '(a,i0,a,i0,a,i0)', 'SORP_VALID=',valid_sorp,' INVALID=',invalid_sorp,' WALL_VALID=',wall_cases
  print '(a)', 'BITWISE_PINNED_BASELINE_WALL_SORPTIVITY=PASS'
contains
  subroutine same_matrix(x,y,label)
    real(real64), intent(in) :: x(:,:), y(:,:)
    character(*), intent(in) :: label
    if(any(shape(x)/=shape(y))) error stop 'shape differs'
    if(any(transfer(x,0_int64,size(x))/=transfer(y,0_int64,size(y)))) then
      print *, 'case=',k,' field=',label
      error stop 'matrix bit pattern differs'
    endif
  end subroutine
  subroutine same_vector(x,y)
    real(real64),intent(in)::x(:),y(:)
    if(any(transfer(x,0_int64,size(x))/=transfer(y,0_int64,size(y)))) error stop 'wall value differs'
  end subroutine
  subroutine copy_request(x,y)
    type(sorptivity_rate_request_t),intent(in)::x
    type(old_request_t),intent(out)::y
    y%num_domains=x%num_domains; y%num_nodes=x%num_nodes; y%top_node=x%top_node
    y%swmbf=x%swmbf; y%matrix_top_saturated_node=x%matrix_top_saturated_node
    y%perched_active=x%perched_active; y%perched_top_node=x%perched_top_node
    y%perched_bottom_node=x%perched_bottom_node; y%step_duration=x%step_duration
    y%flow_reduction=x%flow_reduction; y%bottom_domain=x%bottom_domain; y%top_water_node=x%top_water_node
    y%theta=x%theta; y%theta_s=x%theta_s; y%theta_r=x%theta_r; y%dz=x%dz
    if(allocated(x%diameter)) y%diameter=x%diameter
    y%wall_correction=x%wall_correction; y%sorptivity_max=x%sorptivity_max; y%sorptivity_alpha=x%sorptivity_alpha
    y%domain_fraction=x%domain_fraction; y%wet_fraction=x%wet_fraction
    y%history_sorptivity=x%history_sorptivity; y%history_theta_ref=x%history_theta_ref
    y%history_absorption_time=x%history_absorption_time
  end subroutine
  subroutine copy_wall(x,y)
    type(hydraulic_wall_request_t),intent(in)::x
    type(old_wall_request_t),intent(out)::y
    y%matrix_head=x%matrix_head; y%cell_elevation=x%cell_elevation; y%cell_thickness=x%cell_thickness
    y%macro_level=x%macro_level; y%wet_conductance=x%wet_conductance; y%dry_conductance=x%dry_conductance
    y%unsaturated_mobility=x%unsaturated_mobility; y%mobility_dhead=x%mobility_dhead
    y%full_wall_sorptivity_rate=x%full_wall_sorptivity_rate; y%sorptivity_dhead=x%sorptivity_dhead
    y%flow_reduction=x%flow_reduction
  end subroutine
  subroutine compare_wall()
    if((wr%valid.neqv.wrb%valid).or.(wr%sorptivity_selected.neqv.wrb%sorptivity_selected)) &
      error stop 'wall status differs'
    call same_vector([wr%to_matrix_rate,wr%to_macro_rate,wr%to_matrix_dhead,wr%to_macro_dhead, &
         wr%wet_fraction,wr%unsaturated_wet_fraction,wr%unsaturated_fraction_dhead, &
         wr%saturated_wet_darcy_rate,wr%unsaturated_wet_darcy_rate,wr%unsaturated_sorptivity_rate], &
         [wrb%to_matrix_rate,wrb%to_macro_rate,wrb%to_matrix_dhead,wrb%to_macro_dhead, &
         wrb%wet_fraction,wrb%unsaturated_wet_fraction,wrb%unsaturated_fraction_dhead, &
         wrb%saturated_wet_darcy_rate,wrb%unsaturated_wet_darcy_rate,wrb%unsaturated_sorptivity_rate])
    call same_vector([hydraulic_unsaturated_wall_fraction(w%matrix_head,w%cell_elevation,w%cell_thickness,w%macro_level)], &
         [old_fraction(w%matrix_head,w%cell_elevation,w%cell_thickness,w%macro_level)])
  end subroutine
end program
