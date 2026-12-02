program history_reference_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_history_reference
  implicit none
  type(macropore_material_history_t)::h,changed
  type(macropore_history_reference_config_t)::c
  type(macropore_history_reference_result_t)::r,again
  integer::nd,nf,nq,nt,i,used,controls,endpoint_work,partial_cap,partial_work
  real(real64)::header(11),query,tolerance
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)nd,nf,nq,nt
  read(10,*)header
  h%num_domains=nd;h%num_nodes=1;h%physics_identity=1001;h%source_rule_identity=1002
  h%lineage_id=1003;h%revision=nf;h%accepted_day=header(1)
  h%activation_epoch=[1_int64];h%activation_begin_day=[header(2)];h%common_reference=[header(3)]
  h%matrix_reference_volume_cm=[header(6)]
  c%physics_identity=1001;c%source_rule_identity=1002
  c%height_cm=[header(4)];c%diameter_cm=[header(5)];c%theta_s=[header(7)];c%theta_r=[header(8)]
  c%sorptivity_max=[header(9)];c%sorptivity_alpha=[header(10)];tolerance=header(11)
  allocate(c%nominal_wall_fraction(nd,1),c%source_nodes(nq),c%source_weights(nq))
  read(10,*)c%nominal_wall_fraction
  do i=1,nq
    read(10,*)c%source_nodes(i),c%source_weights(i)
  enddo
  allocate(h%frames(nf),h%patches(0),h%closed_epochs(0))
  do i=1,nf
    associate(f=>h%frames(i))
      f%node=1;f%frame_id=i;f%activation_epoch=1
      allocate(f%capacity_begin_cm(nd),f%capacity_end_cm(nd),f%wet_lower_begin_cm(nd),f%wet_lower_end_cm(nd), &
        f%wet_upper_begin_cm(nd),f%wet_upper_end_cm(nd))
      f%wet_lower_begin_cm=0;f%wet_lower_end_cm=0
      read(10,*)f%begin_day,f%end_day,f%theta_begin,f%theta_end
      read(10,*)f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
    end associate
  enddo
  if(.not.h%ready())error stop 'native raw history fixture'
  used=0;endpoint_work=0
  do i=1,nt
    read(10,*)query
    call evaluate_history_reference(h,c,1,query,tolerance,r,20000-used)
    used=used+r%work_used
    if(query==h%accepted_day)endpoint_work=r%work_used
    if(.not.r%valid)then
      write(*,*)'REFUSAL',i,r%status,r%work_used,r%error_allowance
      error stop 'history reference query'
    endif
    write(*,'(5I8,3ES27.17)')i,r%work_used,r%source_queries,r%geometry_queries,merge(1,0,r%constant_geometry), &
      query,r%reference,r%error_allowance
  enddo
  close(10)
  if(used>20000)error stop 'shared raw history batch cap'
  ! Endpoint cache is never substituted for the actual source recipe.
  changed=h;changed%common_reference=changed%common_reference+.123d0
  call evaluate_history_reference(changed,c,1,query,tolerance,again)
  if(.not.again%valid.or.again%reference/=r%reference)error stop 'cached reference used as source'
  if(endpoint_work<=1)error stop 'missing endpoint work witness'
  partial_cap=endpoint_work-1
  call evaluate_history_reference(h,c,1,h%accepted_day,tolerance,again,partial_cap)
  partial_work=again%work_used
  if(again%valid.or.again%status/=2.or.partial_work/=partial_cap+1.or.again%reference/=0)error stop 'partial source refusal'
  controls=2
  c%source_rule_identity=1004
  call evaluate_history_reference(h,c,1,query,tolerance,again)
  if(again%valid.or.again%reference/=0)error stop 'foreign source identity'
  c%source_rule_identity=1002;controls=controls+1
  changed=h;changed%frames(nf)%wet_upper_end_cm=0
  call evaluate_history_reference(changed,c,1,query,tolerance,again)
  if(again%valid.or.again%reference/=0)error stop 'drying silently interpreted as growth'
  controls=controls+1
  call evaluate_history_reference(h,c,1,query,tolerance,again)
  if(.not.again%valid.or.again%reference/=r%reference)error stop 'direct retry'
  write(*,'(A,4I8)')'HISTORY_REFERENCE_CONTROLS ',controls,used,partial_cap,partial_work
end program
