program material_exchange_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
  use mod_macropore_continuation_state
  use mod_macropore_material_exchange
  implicit none
  type(macropore_continuation_state_t)::old,owned_before,closed
  type(macropore_material_exchange_request_t)::q,bad,prepared
  type(macropore_material_exchange_result_t)::r,direct,retry
  integer::i,j,k,id,ic,mode,nd,n,controls
  integer::preparation_work
  integer::patch_indices(12)
  real(real64)::heights(12),weights(12)
  real(real64)::wet,wall,darcy,gap,age,x(3),w(3)
  logical::ok
  character(2048)::filename,folder,path
  character(8)::tag,label
  call get_command_argument(1,filename);call get_command_argument(2,folder)
  open(10,file=trim(filename),status='old',access='stream',form='unformatted',action='read')
  read(10)tag,nd,n
  if(tag/='S3WG0001'.or.nd/=2.or.n/=2)error stop 'fixture identity'
  call old%initialize(nd,n,ok)
  read(10)old%icp_bottom_domain,old%sorptivity,old%theta_sorption_ref,old%absorption_time, &
    old%volume_domain_cp,old%water_domain_cp,old%dynamic_volume_cp
  close(10)
  q%num_domains=nd;q%num_nodes=n;q%physics_identity=1001;q%source_rule_identity=1002;q%candidate_day=1000000
  q%height_cm=[1d0,1d0];q%diameter_cm=[10d0,10d0];q%theta=[.3d0,.3d0];q%theta_s=[.405d0,.405d0]
  q%theta_r=[.055d0,.055d0];q%matrix_head_cm=[-.2d0,-.2d0];q%conductivity_cm_per_day=[1d0,1d0]
  q%shape_factor=[.15d0,.15d0];q%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  q%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  q%parallel_factor=[.33d0,.33d0];q%common_reference=[.001d0,.001d0]
  q%current_epoch=[1_int64,1_int64]
  allocate(q%nominal_wall_fraction(nd,n),q%macro_head_bottom_cm(nd,n),q%points(12))
  q%nominal_wall_fraction=.5d0;q%capacity_cm=old%volume_domain_cp;q%water_cm=old%water_domain_cp
  x=[-sqrt(.6d0),0d0,sqrt(.6d0)];w=[5d0/9,8d0/9,5d0/9];k=0
  do ic=1,n
    do id=1,nd
      wet=old%water_domain_cp(id,ic)/old%volume_domain_cp(id,ic)
      q%macro_head_bottom_cm(id,ic)=wet
      wall=4*.5d0/10*sqrt(1-sum(old%volume_domain_cp(:,ic)))
      gap=.405d0-.3d0+.001d0-.0005d0
      darcy=8*.15d0*.5d0/100*(.33d0+.67d0*(1-(.105d0/.35d0)**q%sorptivity_alpha(ic)))
      age=(wall*q%sorptivity_max(ic)*(gap/.35d0)**q%sorptivity_alpha(ic)/(2*darcy*(wet/2+.2d0)))**2
      do j=1,3
        k=k+1
        q%points(k)%domain=id;q%points(k)%node=ic
        q%points(k)%activation_epoch=1
        q%points(k)%height_from_bottom_cm=wet*(x(j)+1)/2;q%points(k)%weight_cm=wet*w(j)/2
        q%points(k)%wet_birth_day=q%candidate_day-age;q%points(k)%activation_day=q%candidate_day-age
        q%points(k)%birth_reference=.0005d0
      enddo
    enddo
  enddo
  do i=1,12
    patch_indices(i)=(i-1)/3+1;heights(i)=q%points(i)%height_from_bottom_cm;weights(i)=q%points(i)%weight_cm
  enddo
  call prepare_owned_material_exchange(old,q,patch_indices,heights,weights,prepared,ok,preparation_work)
  if(ok.or.allocated(prepared%points))error stop 'legacy history conversion'
  allocate(old%material_history)
  associate(h=>old%material_history)
    h%num_domains=2;h%num_nodes=2;h%physics_identity=1001;h%source_rule_identity=1002
    h%lineage_id=1003;h%revision=0;h%accepted_day=q%candidate_day
    h%activation_epoch=q%current_epoch;h%common_reference=q%common_reference
    h%matrix_reference_volume_cm=[.95d0,.94d0];h%activation_begin_day=[0d0,0d0]
    allocate(h%frames(2),h%patches(4),h%closed_epochs(0))
    do ic=1,2
      associate(f=>h%frames(ic))
        f%node=ic;f%frame_id=ic;f%activation_epoch=1;f%end_day=q%candidate_day
        f%theta_begin=.3d0;f%theta_end=.3d0
        f%capacity_begin_cm=q%capacity_cm(:,ic);f%capacity_end_cm=q%capacity_cm(:,ic)
        f%wet_lower_begin_cm=[0d0,0d0];f%wet_lower_end_cm=[0d0,0d0]
        f%wet_upper_begin_cm=q%macro_head_bottom_cm(:,ic);f%wet_upper_end_cm=f%wet_upper_begin_cm
      end associate
    enddo
    do i=1,4
      k=3*(i-1)+1
      associate(p=>h%patches(i))
        p%domain=q%points(k)%domain;p%node=q%points(k)%node;p%material_id=i;p%activation_epoch=1
        p%source_frame_id=p%node;p%wet_birth_day=q%points(k)%wet_birth_day;p%activation_day=q%points(k)%activation_day
        p%initial_sorptivity=.01d0;p%birth_reference=q%points(k)%birth_reference
        p%support_upper_cm=q%macro_head_bottom_cm(p%domain,p%node)
      end associate
    enddo
  end associate
  if(.not.old%ready())error stop 'owned history fixture'
  owned_before=old
  do mode=1,7
    bad=q
    if(mode==1.or.mode==2)then
      do i=1,size(bad%points)
        age=q%candidate_day-q%points(i)%activation_day
        if(mode==1)age=age*.01d0
        if(mode==2)age=age*100
        bad%points(i)%activation_day=q%candidate_day-age
        bad%points(i)%wet_birth_day=bad%points(i)%activation_day
      enddo
    endif
    if(mode==4)then
      do i=1,size(bad%points)
        bad%points(i)%wet_birth_day=0
      enddo
    endif
    if(mode==5)then
      bad%capacity_cm(1,:)=q%capacity_cm(1,:)+.005d0
      bad%capacity_cm(2,:)=sum(q%capacity_cm,dim=1)-bad%capacity_cm(1,:)
      bad%water_cm=bad%capacity_cm*q%macro_head_bottom_cm
    endif
    if(mode==6)then
      bad%capacity_cm=q%capacity_cm*1.1d0;bad%water_cm=bad%capacity_cm*q%macro_head_bottom_cm
    endif
    if(mode==7)bad%common_reference=bad%common_reference+.0001d0
    call evaluate_material_exchange(bad,1001_int64,1002_int64,r)
    if(.not.r%valid)error stop 'valid material rate'
    write(label,'(I0)')mode;path=trim(folder)//'/case'//trim(label)//'.txt'
    call write_request(bad,path)
    write(*,'(4I6,*(ES26.17,1X))')mode,r%work_used,r%sorptivity_winners,r%darcy_winners, &
      r%rate_cm_per_day,r%sorptivity_potential_cm_per_day,r%darcy_potential_cm_per_day
    if(mode==3)direct=r
    if(mode==4.or.mode==5)then
      if(any(r%rate_cm_per_day/=direct%rate_cm_per_day))error stop 'physical clock/nominal partition changed'
    endif
  enddo
  call prepare_owned_material_exchange(old,q,patch_indices,heights,weights,prepared,ok,preparation_work,5)
  if(ok.or.preparation_work/=6.or.allocated(prepared%points))error stop 'partial preparation work'
  call prepare_owned_material_exchange(old,q,patch_indices,heights,weights,prepared,ok,preparation_work,17)
  if(.not.ok)error stop 'owned view preparation'
  if(preparation_work/=12)error stop 'preparation work count'
  call evaluate_material_exchange(prepared,1001_int64,1002_int64,r,17-preparation_work)
  if(r%valid.or.r%status/=2.or.preparation_work+r%work_used/=18.or.allocated(r%rate_cm_per_day)) &
    error stop 'shared preparation and rate budget'
  if(.not.old%same_values(owned_before))error stop 'shared refusal changed state'
  call evaluate_material_exchange(prepared,1001_int64,1002_int64,r,20000-preparation_work)
  if(.not.r%valid.or.any(r%rate_cm_per_day/=direct%rate_cm_per_day))error stop 'owned view rate'
  if(.not.old%same_values(owned_before))error stop 'owned view changed state'
  closed=old;closed%material_history%patches(1)%disposition=3
  closed%material_history%patches(1)%closed_day=q%candidate_day-1
  closed%material_history%patches(1)%closed_reference=.001d0
  if(.not.closed%ready())error stop 'closed material fixture'
  call prepare_owned_material_exchange(closed,q,patch_indices,heights,weights,prepared,ok,preparation_work)
  if(ok.or.allocated(prepared%points))error stop 'closed material consumed'
  controls=0
  call evaluate_material_exchange(q,1001_int64,1002_int64,retry,5)
  if(retry%valid.or.retry%status/=2.or.retry%work_used/=6.or.allocated(retry%rate_cm_per_day))error stop 'partial work'
  call evaluate_material_exchange(q,1001_int64,1002_int64,retry)
  if(.not.retry%valid.or.any(retry%rate_cm_per_day/=direct%rate_cm_per_day))error stop 'direct retry'
  do mode=1,9
    bad=q
    select case(mode)
    case(1);bad%physics_identity=1003
    case(2);bad%source_rule_identity=1003
    case(3);bad%points(1)%activation_day=q%candidate_day
    case(4);bad%points(1)%birth_reference=.01d0
    case(5);bad%points(1)%weight_cm=.001d0
    case(6);bad%water_cm(1,1)=.1d0
    case(7);bad%theta=bad%theta_s
    case(8);bad%common_reference(1)=ieee_value(0d0,ieee_quiet_nan)
    case(9);bad%points(1)%activation_epoch=2
    end select
    call evaluate_material_exchange(bad,1001_int64,1002_int64,r)
    if(r%valid.or.allocated(r%rate_cm_per_day))error stop 'invalid material request'
    controls=controls+1
  enddo
  write(*,'(A,I6)')'MATERIAL_EXCHANGE_CONTROLS ',controls
contains
  subroutine write_request(a,p)
    type(macropore_material_exchange_request_t),intent(in)::a
    character(*),intent(in)::p
    integer::ic,i
    open(20,file=p,status='replace',action='write')
    write(20,*)a%num_domains,a%num_nodes,size(a%points)
    write(20,'(ES26.17)')a%candidate_day
    do ic=1,a%num_nodes
      write(20,'(*(ES26.17,1X))')a%height_cm(ic),a%diameter_cm(ic),a%theta(ic),a%theta_s(ic),a%theta_r(ic), &
        a%matrix_head_cm(ic),a%conductivity_cm_per_day(ic),a%shape_factor(ic),a%sorptivity_max(ic), &
        a%sorptivity_alpha(ic),a%parallel_factor(ic),a%common_reference(ic)
      write(20,'(*(ES26.17,1X))')a%nominal_wall_fraction(:,ic),a%capacity_cm(:,ic),a%water_cm(:,ic),a%macro_head_bottom_cm(:,ic)
    enddo
    do i=1,size(a%points)
      associate(b=>a%points(i))
        write(20,'(2I6,*(ES26.17,1X))')b%domain,b%node,b%height_from_bottom_cm,b%weight_cm, &
          b%wet_birth_day,b%activation_day,b%birth_reference
      end associate
    enddo
    close(20)
  end subroutine
end program
