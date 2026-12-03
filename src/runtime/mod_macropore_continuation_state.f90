module mod_macropore_continuation_state
  use, intrinsic :: iso_fortran_env, only: int64, real64
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  private
  integer(int64),parameter,public::MACRO_CONTACT_PATH_POOLED_AFFINE_ACTUAL=1_int64

  ! Explicit experimental material-history ownership. No implicit conversion
  ! from the legacy three scalar histories and no production codec implied.
  type, public :: macropore_material_patch_t
    integer :: domain=0,node=0,disposition=0
    integer(int64) :: material_id=0,activation_epoch=0,source_frame_id=0
    real(real64) :: wet_birth_day=0,activation_day=0,initial_sorptivity=0,birth_reference=0
    real(real64) :: support_lower_cm=0,support_upper_cm=0,closed_day=0,closed_reference=0
  end type

  type, public :: macropore_material_frame_t
    integer :: node=0
    integer(int64) :: frame_id=0,activation_epoch=0
    real(real64) :: begin_day=0,end_day=0,theta_begin=0,theta_end=0
    ! Raw geometry/contact endpoints retain the declared affine history;
    ! actual source-node Tbirth is stored separately in material patches.
    real(real64),allocatable :: capacity_begin_cm(:),capacity_end_cm(:)
    real(real64),allocatable :: wet_lower_begin_cm(:),wet_lower_end_cm(:)
    real(real64),allocatable :: wet_upper_begin_cm(:),wet_upper_end_cm(:)
    ! Schema3 preserves the actual stock inputs of the pooled contact path.
    real(real64),allocatable :: water_begin_cm(:),water_end_cm(:)
  end type

  type, public :: macropore_material_closed_epoch_t
    integer :: node=0
    integer(int64) :: epoch_id=0
    ! Schema2 retains the actual rule of each closed absorption episode.
    ! Schema1 requires zero here and keeps its historical implicit rule.
    integer(int64) :: source_rule_identity=0
    real(real64) :: begin_day=0,end_day=0,reference=0
  end type

  type, public :: macropore_material_history_t
    integer :: schema=1,num_domains=0,num_nodes=0
    integer(int64) :: physics_identity=0,source_rule_identity=0,lineage_id=0,revision=-1
    integer(int64) :: contact_path_identity=0
    integer :: contact_top_node=0
    integer,allocatable :: contact_bottom_domain(:)
    real(real64),allocatable :: contact_height_cm(:)
    real(real64) :: accepted_day=0
    integer(int64),allocatable :: activation_epoch(:)
    real(real64),allocatable :: common_reference(:),matrix_reference_volume_cm(:),activation_begin_day(:)
    type(macropore_material_patch_t),allocatable :: patches(:)
    type(macropore_material_frame_t),allocatable :: frames(:)
    type(macropore_material_closed_epoch_t),allocatable :: closed_epochs(:)
  contains
    procedure :: ready => material_history_ready
    procedure :: same_values => material_history_same_values
    procedure :: payload_bytes => material_history_payload_bytes
  end type

  type, public :: macropore_continuation_state_t
    integer :: num_domains = 0
    integer :: num_nodes = 0
    integer, allocatable :: icp_bottom_domain(:)
    real(real64), allocatable :: sorptivity(:,:)
    real(real64), allocatable :: theta_sorption_ref(:,:)
    real(real64), allocatable :: absorption_time(:,:)
    real(real64), allocatable :: volume_domain_cp(:,:)
    real(real64), allocatable :: water_domain_cp(:,:)
    real(real64), allocatable :: dynamic_volume_cp(:)
    type(macropore_material_history_t), allocatable :: material_history
  contains
    procedure, public :: initialize => macropore_state_initialize
    procedure, public :: clear => macropore_state_clear
    procedure, public :: ready => macropore_state_ready
    procedure, public :: same_values => macropore_state_same_values
    procedure, public :: payload_bytes => macropore_state_payload_bytes
  end type macropore_continuation_state_t

  public :: copy_macropore_continuation_state

contains

  subroutine macropore_state_initialize(self, num_domains, num_nodes, ok)
    class(macropore_continuation_state_t), intent(inout) :: self
    integer, intent(in) :: num_domains, num_nodes
    logical, intent(out) :: ok

    ok = .false.
    call self%clear()
    if (num_domains <= 0 .or. num_nodes <= 0) return

    allocate(self%icp_bottom_domain(num_domains))
    allocate(self%sorptivity(num_domains,num_nodes))
    allocate(self%theta_sorption_ref(num_domains,num_nodes))
    allocate(self%absorption_time(num_domains,num_nodes))
    allocate(self%volume_domain_cp(num_domains,num_nodes))
    allocate(self%water_domain_cp(num_domains,num_nodes))
    allocate(self%dynamic_volume_cp(num_nodes))

    self%num_domains = num_domains
    self%num_nodes = num_nodes
    self%icp_bottom_domain = 0
    self%sorptivity = 0.0_real64
    self%theta_sorption_ref = 0.0_real64
    self%absorption_time = 0.0_real64
    self%volume_domain_cp = 0.0_real64
    self%water_domain_cp = 0.0_real64
    self%dynamic_volume_cp = 0.0_real64
    ok = .true.
  end subroutine macropore_state_initialize

  subroutine macropore_state_clear(self)
    class(macropore_continuation_state_t), intent(inout) :: self
    if (allocated(self%icp_bottom_domain)) deallocate(self%icp_bottom_domain)
    if (allocated(self%sorptivity)) deallocate(self%sorptivity)
    if (allocated(self%theta_sorption_ref)) deallocate(self%theta_sorption_ref)
    if (allocated(self%absorption_time)) deallocate(self%absorption_time)
    if (allocated(self%volume_domain_cp)) deallocate(self%volume_domain_cp)
    if (allocated(self%water_domain_cp)) deallocate(self%water_domain_cp)
    if (allocated(self%dynamic_volume_cp)) deallocate(self%dynamic_volume_cp)
    if (allocated(self%material_history)) deallocate(self%material_history)
    self%num_domains = 0
    self%num_nodes = 0
  end subroutine macropore_state_clear

  pure logical function macropore_state_ready(self) result(ready)
    class(macropore_continuation_state_t), intent(in) :: self

    ready = self%num_domains > 0 .and. self%num_nodes > 0
    if (.not. ready) return
    ready = allocated(self%icp_bottom_domain) .and. allocated(self%sorptivity) .and. &
         allocated(self%theta_sorption_ref) .and. allocated(self%absorption_time) .and. &
         allocated(self%volume_domain_cp) .and. allocated(self%water_domain_cp) .and. &
         allocated(self%dynamic_volume_cp)
    if (.not. ready) return
    ready = size(self%icp_bottom_domain) == self%num_domains .and. &
         all(shape(self%sorptivity) == [self%num_domains,self%num_nodes]) .and. &
         all(shape(self%theta_sorption_ref) == [self%num_domains,self%num_nodes]) .and. &
         all(shape(self%absorption_time) == [self%num_domains,self%num_nodes]) .and. &
         all(shape(self%volume_domain_cp) == [self%num_domains,self%num_nodes]) .and. &
         all(shape(self%water_domain_cp) == [self%num_domains,self%num_nodes]) .and. &
         size(self%dynamic_volume_cp) == self%num_nodes
    if (.not.ready) return
    if (allocated(self%material_history)) then
      ready=self%material_history%ready()
      if (.not.ready) return
      ready=self%material_history%num_domains==self%num_domains.and.self%material_history%num_nodes==self%num_nodes
      if(.not.ready)return
      if(self%material_history%schema==3)then
        ready=pooled_owner_matches_history(self)
      endif
    endif
  end function macropore_state_ready

  pure logical function macropore_state_same_values(self, other) result(same)
    class(macropore_continuation_state_t), intent(in) :: self
    type(macropore_continuation_state_t), intent(in) :: other

    same = self%ready() .and. other%ready()
    if (.not. same) return
    same = self%num_domains == other%num_domains .and. self%num_nodes == other%num_nodes
    if (.not. same) return
    same = all(self%icp_bottom_domain == other%icp_bottom_domain) .and. &
         all(same_real_bits(self%sorptivity, other%sorptivity)) .and. &
         all(same_real_bits(self%theta_sorption_ref, other%theta_sorption_ref)) .and. &
         all(same_real_bits(self%absorption_time, other%absorption_time)) .and. &
         all(same_real_bits(self%volume_domain_cp, other%volume_domain_cp)) .and. &
         all(same_real_bits(self%water_domain_cp, other%water_domain_cp)) .and. &
         all(same_real_bits(self%dynamic_volume_cp, other%dynamic_volume_cp))
    if (.not.same) return
    same=allocated(self%material_history).eqv.allocated(other%material_history)
    if (.not.same) return
    if (allocated(self%material_history)) same=self%material_history%same_values(other%material_history)
  end function macropore_state_same_values

  pure elemental logical function same_real_bits(left, right) result(same)
    real(real64), intent(in) :: left, right
    same = transfer(left, 0_int64) == transfer(right, 0_int64)
  end function same_real_bits

  integer(int64) function macropore_state_payload_bytes(self) result(bytes)
    class(macropore_continuation_state_t), intent(in) :: self
    bytes = 0_int64
    if (allocated(self%icp_bottom_domain)) bytes = bytes + &
         int(storage_size(0)/8,int64)*size(self%icp_bottom_domain,kind=int64)
    if (allocated(self%sorptivity)) bytes = bytes + 8_int64*size(self%sorptivity,kind=int64)
    if (allocated(self%theta_sorption_ref)) bytes = bytes + 8_int64*size(self%theta_sorption_ref,kind=int64)
    if (allocated(self%absorption_time)) bytes = bytes + 8_int64*size(self%absorption_time,kind=int64)
    if (allocated(self%volume_domain_cp)) bytes = bytes + 8_int64*size(self%volume_domain_cp,kind=int64)
    if (allocated(self%water_domain_cp)) bytes = bytes + 8_int64*size(self%water_domain_cp,kind=int64)
    if (allocated(self%dynamic_volume_cp)) bytes = bytes + 8_int64*size(self%dynamic_volume_cp,kind=int64)
    if (allocated(self%material_history)) bytes=bytes+self%material_history%payload_bytes()
  end function macropore_state_payload_bytes

  subroutine copy_macropore_continuation_state(source, target, ok)
    type(macropore_continuation_state_t), intent(in) :: source
    type(macropore_continuation_state_t), intent(inout) :: target
    logical, intent(out) :: ok

    ok = .false.
    call target%clear()
    if (.not. source%ready()) return
    target = source
    ok = target%ready()
  end subroutine copy_macropore_continuation_state

  pure logical function material_history_ready(self) result(ok)
    class(macropore_material_history_t),intent(in)::self
    integer::n,nd,i,j,k,npositive
    real(real64),allocatable::last_frame_end(:)
    integer,allocatable::positive_closed(:)
    type(macropore_material_patch_t)::p
    type(macropore_material_closed_epoch_t)::c
    ok=.false.;n=self%num_nodes;nd=self%num_domains
    if((self%schema/=1.and.self%schema/=2.and.self%schema/=3).or.n<=0.or.nd<=0)return
    if(self%schema/=3)then
      if(self%contact_path_identity/=0.or.self%contact_top_node/=0.or. &
         allocated(self%contact_bottom_domain).or.allocated(self%contact_height_cm))return
    else
      if(self%contact_path_identity/=MACRO_CONTACT_PATH_POOLED_AFFINE_ACTUAL)return
      if(self%contact_top_node<1.or.self%contact_top_node>n)return
      if(.not.allocated(self%contact_bottom_domain).or..not.allocated(self%contact_height_cm))return
      if(size(self%contact_bottom_domain)/=nd.or.size(self%contact_height_cm)/=n)return
      if(any(self%contact_bottom_domain<self%contact_top_node).or.any(self%contact_bottom_domain>n))return
      if(.not.all(ieee_is_finite(self%contact_height_cm)))return
      if(any(self%contact_height_cm<=0))return
    endif
    if(min(self%physics_identity,self%source_rule_identity,self%lineage_id)<=0.or.self%revision<0)return
    if(.not.ieee_is_finite(self%accepted_day))return
    if(self%accepted_day<0)return
    if(.not.allocated(self%activation_epoch).or..not.allocated(self%common_reference).or. &
       .not.allocated(self%matrix_reference_volume_cm).or..not.allocated(self%activation_begin_day))return
    if(size(self%activation_epoch)/=n.or.size(self%common_reference)/=n.or. &
       size(self%matrix_reference_volume_cm)/=n.or.size(self%activation_begin_day)/=n)return
    if(self%schema==1)then
      if(any(self%activation_epoch<=0))return
    else
      if(any(self%activation_epoch<0))return
    endif
    if(.not.all(ieee_is_finite(self%common_reference)).or..not.all(ieee_is_finite(self%matrix_reference_volume_cm)).or. &
       .not.all(ieee_is_finite(self%activation_begin_day)))return
    if(any(self%common_reference<0).or.any(self%matrix_reference_volume_cm<=0).or. &
       any(self%activation_begin_day<0).or.any(self%activation_begin_day>self%accepted_day))return
    do i=1,n
      if(self%activation_epoch(i)==0)then
        if(self%common_reference(i)/=0.or.self%activation_begin_day(i)/=0)return
      endif
    enddo
    if(.not.allocated(self%patches).or..not.allocated(self%frames).or..not.allocated(self%closed_epochs))return
    ! One bounded allocation contract, independent of proposal source work.
    ! A caller must refuse rather than truncate any of these exact histories.
    if(max(size(self%patches),size(self%frames),size(self%closed_epochs))>20000)return
    allocate(last_frame_end(n));last_frame_end=-1.0_real64
    do i=1,size(self%frames)
      associate(f=>self%frames(i))
        if(f%node<1.or.f%node>n.or.f%frame_id/=int(i,int64).or.f%activation_epoch<0)return
        if(self%schema==1.and.f%activation_epoch==0)return
        if(.not.all(ieee_is_finite([f%begin_day,f%end_day,f%theta_begin,f%theta_end])))return
        if(f%begin_day<0.or.f%end_day<=f%begin_day.or.f%end_day>self%accepted_day.or. &
           min(f%theta_begin,f%theta_end)<0.or.max(f%theta_begin,f%theta_end)>1)return
        if(.not.allocated(f%capacity_begin_cm).or..not.allocated(f%capacity_end_cm).or. &
           .not.allocated(f%wet_lower_begin_cm).or..not.allocated(f%wet_lower_end_cm).or. &
           .not.allocated(f%wet_upper_begin_cm).or..not.allocated(f%wet_upper_end_cm))return
        if(size(f%capacity_begin_cm)/=nd.or.size(f%capacity_end_cm)/=nd.or. &
           size(f%wet_lower_begin_cm)/=nd.or.size(f%wet_lower_end_cm)/=nd.or. &
           size(f%wet_upper_begin_cm)/=nd.or.size(f%wet_upper_end_cm)/=nd)return
        if(.not.all(ieee_is_finite(f%capacity_begin_cm)).or..not.all(ieee_is_finite(f%capacity_end_cm)).or. &
           .not.all(ieee_is_finite(f%wet_lower_begin_cm)).or..not.all(ieee_is_finite(f%wet_lower_end_cm)).or. &
           .not.all(ieee_is_finite(f%wet_upper_begin_cm)).or..not.all(ieee_is_finite(f%wet_upper_end_cm)))return
        if(any(f%capacity_begin_cm<0).or.any(f%capacity_end_cm<0).or.any(f%wet_lower_begin_cm<0).or. &
           any(f%wet_lower_end_cm<0).or.any(f%wet_upper_begin_cm<f%wet_lower_begin_cm).or. &
           any(f%wet_upper_end_cm<f%wet_lower_end_cm))return
        if(self%schema/=3)then
          if(allocated(f%water_begin_cm).or.allocated(f%water_end_cm))return
        endif
        if(last_frame_end(f%node)>f%begin_day)return
        last_frame_end(f%node)=f%end_day
      end associate
    enddo
    if(self%schema==3)then
      if(.not.pooled_history_frames_valid(self))return
    endif
    if(self%accepted_day>0)then
      if(any(last_frame_end/=self%accepted_day))return
    endif
    allocate(positive_closed(size(self%closed_epochs)));npositive=0
    do i=1,size(self%closed_epochs)
      c=self%closed_epochs(i)
      if(c%node<1.or.c%node>n.or.c%epoch_id<=0)return
      if(self%activation_epoch(c%node)>0)then
        if(c%epoch_id>=self%activation_epoch(c%node))return
      endif
      if(self%schema==1.and.c%source_rule_identity/=0)return
      if(self%schema>=2.and.c%source_rule_identity<=0)return
      if(.not.all(ieee_is_finite([c%begin_day,c%end_day,c%reference])))return
      if(c%begin_day<0.or.c%end_day<c%begin_day.or.c%reference<0)return
      if(self%activation_epoch(c%node)>0)then
        if(c%end_day>self%activation_begin_day(c%node))return
      else
        if(c%end_day>self%accepted_day)return
      endif
      if(i>1)then
        if(self%closed_epochs(i-1)%node>c%node)return
        if(self%closed_epochs(i-1)%node==c%node)then
          if(self%closed_epochs(i-1)%epoch_id>=c%epoch_id.or.self%closed_epochs(i-1)%end_day>c%begin_day)return
        endif
      endif
      if(c%end_day>c%begin_day)then
        npositive=npositive+1;positive_closed(npositive)=i
      endif
    enddo
    do i=1,size(self%frames)
      associate(f=>self%frames(i))
        if(f%activation_epoch==0)then
          if(self%activation_epoch(f%node)>0)then
            if(f%end_day>self%activation_begin_day(f%node))return
          endif
          if(inactive_frame_overlaps_closed(self,positive_closed(:npositive),f%node,f%begin_day,f%end_day))return
        else if(f%activation_epoch==self%activation_epoch(f%node))then
          if(f%begin_day<self%activation_begin_day(f%node))return
        else
          k=closed_epoch_index(self,f%node,f%activation_epoch)
          if(k==0)return
          if(f%begin_day<self%closed_epochs(k)%begin_day.or.f%end_day>self%closed_epochs(k)%end_day)return
        endif
      end associate
    enddo
    do i=1,size(self%patches)
      p=self%patches(i)
      if(p%domain<1.or.p%domain>nd.or.p%node<1.or.p%node>n.or.p%material_id<=0.or. &
         p%activation_epoch<0.or.p%source_frame_id<=0.or.p%disposition<0.or.p%disposition>3)return
      if(self%schema==1.and.p%activation_epoch==0)return
      if(.not.all(ieee_is_finite([p%wet_birth_day,p%activation_day,p%initial_sorptivity,p%birth_reference, &
           p%support_lower_cm,p%support_upper_cm,p%closed_day,p%closed_reference])))return
      if(p%wet_birth_day<0.or.p%initial_sorptivity<0.or.p%birth_reference<0.or.p%support_lower_cm<0.or. &
         p%support_upper_cm<=p%support_lower_cm)return
      if(p%source_frame_id>size(self%frames,kind=int64))return
      j=int(p%source_frame_id)
      if(self%frames(j)%node/=p%node.or.self%frames(j)%activation_epoch/=p%activation_epoch)return
      if(p%activation_epoch==0)then
        if(p%disposition/=2.or.p%activation_day/=0.or.p%initial_sorptivity/=0.or.p%birth_reference/=0.or. &
           p%closed_day/=0.or.p%closed_reference/=0)return
        if(p%wet_birth_day<self%frames(j)%begin_day.or.p%wet_birth_day>self%frames(j)%end_day)return
      else
        if(p%activation_day<p%wet_birth_day.or.p%activation_day>self%accepted_day)return
        if(p%activation_day<self%frames(j)%begin_day.or.p%activation_day>self%frames(j)%end_day)return
      endif
      if(p%activation_epoch==0)then
        ! Physical-only wet material has never had an absorption activation.
      else if(p%disposition==0)then
        if(p%activation_epoch/=self%activation_epoch(p%node).or.p%closed_day/=0.or.p%closed_reference/=0)return
        if(p%activation_day<self%activation_begin_day(p%node).or.p%birth_reference>self%common_reference(p%node))return
      else
        if(p%closed_day<p%activation_day.or.p%closed_day>self%accepted_day.or.p%closed_reference<p%birth_reference)return
        if(self%activation_epoch(p%node)>0)then
          if(p%activation_epoch>self%activation_epoch(p%node))return
        endif
        if(p%activation_epoch/=self%activation_epoch(p%node))then
          k=closed_epoch_index(self,p%node,p%activation_epoch)
          if(k==0)return
          if(p%closed_day>self%closed_epochs(k)%end_day.or.p%closed_reference>self%closed_epochs(k)%reference)return
        else
          if(p%closed_reference>self%common_reference(p%node))return
        endif
      endif
      if(i>1)then
        if(self%patches(i-1)%material_id>p%material_id)return
        if(self%patches(i-1)%material_id==p%material_id)then
          ! A saturated activation may close and reactivate the same physical
          ! contact. Its wet birth/support do not restart with absorption age.
          associate(previous=>self%patches(i-1))
            if(previous%activation_epoch>=p%activation_epoch.or.previous%disposition/=2)return
            if(previous%domain/=p%domain.or.previous%node/=p%node.or.previous%closed_day>p%activation_day)return
            if(.not.all(same_real_bits([previous%wet_birth_day,previous%support_lower_cm,previous%support_upper_cm], &
                 [p%wet_birth_day,p%support_lower_cm,p%support_upper_cm])))return
          end associate
        endif
      endif
    enddo
    ok=.true.
  end function material_history_ready

  pure logical function inactive_frame_overlaps_closed(self,indices,node,begin_day,end_day) result(overlap)
    class(macropore_material_history_t),intent(in)::self
    integer,intent(in)::indices(:),node
    real(real64),intent(in)::begin_day,end_day
    integer::lo,hi,mid,last
    overlap=.false.;lo=1;hi=size(indices);last=0
    ! Positive-length closed intervals are already sorted and disjoint. A
    ! binary search avoids a frames-times-epochs scan at the allocation cap.
    do while(lo<=hi)
      mid=lo+(hi-lo)/2
      associate(c=>self%closed_epochs(indices(mid)))
        if(c%node<node.or.(c%node==node.and.c%begin_day<end_day))then
          last=mid;lo=mid+1
        else
          hi=mid-1
        endif
      end associate
    enddo
    if(last>0)then
      associate(c=>self%closed_epochs(indices(last)))
        overlap=c%node==node.and.c%end_day>begin_day
      end associate
    endif
  end function

  pure integer function closed_epoch_index(self,node,epoch) result(index)
    class(macropore_material_history_t),intent(in)::self
    integer,intent(in)::node
    integer(int64),intent(in)::epoch
    integer::lo,hi,mid
    index=0;lo=1;hi=size(self%closed_epochs)
    do while(lo<=hi)
      mid=lo+(hi-lo)/2
      associate(c=>self%closed_epochs(mid))
        if(c%node==node.and.c%epoch_id==epoch)then
          index=mid;return
        else if(c%node<node)then
          lo=mid+1
        else if(c%node==node.and.c%epoch_id<epoch)then
          lo=mid+1
        else
          hi=mid-1
        endif
      end associate
    enddo
  end function closed_epoch_index

  pure logical function pooled_stock_arrays_valid(h,capacity,water) result(ok)
    type(macropore_material_history_t),intent(in)::h
    real(real64),intent(in)::capacity(:,:),water(:,:)
    integer::id,node
    logical::above
    ok=.false.
    if(.not.all(ieee_is_finite(capacity)).or..not.all(ieee_is_finite(water)))return
    if(any(capacity<0).or.any(water<0).or.any(water>capacity))return
    if(any(sum(capacity,dim=1)>=h%contact_height_cm))return
    do id=1,h%num_domains
      above=.false.
      do node=h%num_nodes,1,-1
        if(node<h%contact_top_node.or.node>h%contact_bottom_domain(id))then
          if(capacity(id,node)/=0.or.water(id,node)/=0)return
          cycle
        endif
        if(capacity(id,node)==0)cycle
        if(above.and.water(id,node)>0)return
        if(water(id,node)<capacity(id,node))above=.true.
      enddo
    enddo
    ok=.true.
  end function

  pure logical function pooled_history_frames_valid(h) result(ok)
    type(macropore_material_history_t),intent(in)::h
    real(real64),allocatable::c0(:,:),c1(:,:),w0(:,:),w1(:,:)
    real(real64)::height0,height1
    integer::n,nd,nf,g,node,id,j,previous
    ok=.false.;n=h%num_nodes;nd=h%num_domains;nf=size(h%frames)
    if(mod(nf,n)/=0)return
    if(nf==0)then
      ok=h%accepted_day==0;return
    endif
    allocate(c0(nd,n),c1(nd,n),w0(nd,n),w1(nd,n))
    do g=1,nf,n
      do node=1,n
        j=g+node-1
        associate(f=>h%frames(j))
          if(f%node/=node)return
          if(.not.same_real_bits(f%begin_day,h%frames(g)%begin_day).or. &
             .not.same_real_bits(f%end_day,h%frames(g)%end_day))return
          if(.not.allocated(f%water_begin_cm).or..not.allocated(f%water_end_cm))return
          if(size(f%water_begin_cm)/=nd.or.size(f%water_end_cm)/=nd)return
          if(.not.all(ieee_is_finite(f%water_begin_cm)).or..not.all(ieee_is_finite(f%water_end_cm)))return
          c0(:,node)=f%capacity_begin_cm;c1(:,node)=f%capacity_end_cm
          w0(:,node)=f%water_begin_cm;w1(:,node)=f%water_end_cm
          if(any(w0(:,node)<0).or.any(w1(:,node)<0).or.any(w0(:,node)>c0(:,node)).or. &
             any(w1(:,node)>c1(:,node)))return
          if(any((c0(:,node)==0).neqv.(c1(:,node)==0)))return
          if(any(f%wet_lower_begin_cm/=0).or.any(f%wet_lower_end_cm/=0))return
          do id=1,nd
            height0=0;height1=0
            if(c0(id,node)>0)height0=w0(id,node)/c0(id,node)*h%contact_height_cm(node)
            if(c1(id,node)>0)height1=w1(id,node)/c1(id,node)*h%contact_height_cm(node)
            if(.not.same_real_bits(height0,f%wet_upper_begin_cm(id)).or. &
               .not.same_real_bits(height1,f%wet_upper_end_cm(id)))return
          enddo
          if(g>1)then
            previous=j-n
            if(.not.same_real_bits(f%begin_day,h%frames(previous)%end_day).or. &
               .not.same_real_bits(f%theta_begin,h%frames(previous)%theta_end))return
            if(.not.all(same_real_bits(f%capacity_begin_cm,h%frames(previous)%capacity_end_cm)).or. &
               .not.all(same_real_bits(f%water_begin_cm,h%frames(previous)%water_end_cm)))return
          endif
        end associate
      enddo
      if(.not.pooled_stock_arrays_valid(h,c0,w0).or..not.pooled_stock_arrays_valid(h,c1,w1))return
    enddo
    ok=.true.
  end function

  pure logical function pooled_owner_matches_history(state) result(ok)
    type(macropore_continuation_state_t),intent(in)::state
    integer::n,nf,node,j
    ok=.false.;n=state%num_nodes
    associate(h=>state%material_history)
      if(any(state%icp_bottom_domain/=h%contact_bottom_domain))return
      if(.not.pooled_stock_arrays_valid(h,state%volume_domain_cp,state%water_domain_cp))return
      nf=size(h%frames)
      if(nf>0)then
        do node=1,n
          j=nf-n+node
          if(.not.all(same_real_bits(state%volume_domain_cp(:,node),h%frames(j)%capacity_end_cm)).or. &
             .not.all(same_real_bits(state%water_domain_cp(:,node),h%frames(j)%water_end_cm)))return
        enddo
      endif
    end associate
    ok=.true.
  end function

  pure logical function material_history_same_values(self,other) result(same)
    class(macropore_material_history_t),intent(in)::self
    type(macropore_material_history_t),intent(in)::other
    integer::i
    same=.false.
    if(.not.self%ready().or..not.other%ready())return
    if(self%schema/=other%schema.or.self%num_nodes/=other%num_nodes.or.self%num_domains/=other%num_domains)return
    if(self%schema==3)then
      if(self%contact_path_identity/=other%contact_path_identity.or.self%contact_top_node/=other%contact_top_node)return
      if(any(self%contact_bottom_domain/=other%contact_bottom_domain).or. &
         .not.all(same_real_bits(self%contact_height_cm,other%contact_height_cm)))return
    endif
    if(self%physics_identity/=other%physics_identity.or.self%source_rule_identity/=other%source_rule_identity.or. &
       self%lineage_id/=other%lineage_id.or.self%revision/=other%revision)return
    if(.not.same_real_bits(self%accepted_day,other%accepted_day))return
    if(any(self%activation_epoch/=other%activation_epoch).or. &
       .not.all(same_real_bits(self%common_reference,other%common_reference)).or. &
       .not.all(same_real_bits(self%matrix_reference_volume_cm,other%matrix_reference_volume_cm)).or. &
       .not.all(same_real_bits(self%activation_begin_day,other%activation_begin_day)))return
    if(size(self%patches)/=size(other%patches).or.size(self%frames)/=size(other%frames).or. &
       size(self%closed_epochs)/=size(other%closed_epochs))return
    do i=1,size(self%patches)
      associate(a=>self%patches(i),b=>other%patches(i))
        if(a%domain/=b%domain.or.a%node/=b%node.or.a%disposition/=b%disposition.or.a%material_id/=b%material_id.or. &
           a%activation_epoch/=b%activation_epoch.or.a%source_frame_id/=b%source_frame_id)return
        if(.not.all(same_real_bits([a%wet_birth_day,a%activation_day,a%initial_sorptivity,a%birth_reference, &
             a%support_lower_cm,a%support_upper_cm,a%closed_day,a%closed_reference], &
             [b%wet_birth_day,b%activation_day,b%initial_sorptivity,b%birth_reference, &
             b%support_lower_cm,b%support_upper_cm,b%closed_day,b%closed_reference])))return
      end associate
    enddo
    do i=1,size(self%frames)
      associate(a=>self%frames(i),b=>other%frames(i))
        if(a%node/=b%node.or.a%frame_id/=b%frame_id.or.a%activation_epoch/=b%activation_epoch)return
        if(.not.all(same_real_bits([a%begin_day,a%end_day,a%theta_begin,a%theta_end], &
             [b%begin_day,b%end_day,b%theta_begin,b%theta_end])))return
        if(.not.all(same_real_bits(a%capacity_begin_cm,b%capacity_begin_cm)).or. &
           .not.all(same_real_bits(a%capacity_end_cm,b%capacity_end_cm)).or. &
           .not.all(same_real_bits(a%wet_lower_begin_cm,b%wet_lower_begin_cm)).or. &
           .not.all(same_real_bits(a%wet_lower_end_cm,b%wet_lower_end_cm)).or. &
           .not.all(same_real_bits(a%wet_upper_begin_cm,b%wet_upper_begin_cm)).or. &
           .not.all(same_real_bits(a%wet_upper_end_cm,b%wet_upper_end_cm)))return
        if(self%schema==3)then
          if(.not.all(same_real_bits(a%water_begin_cm,b%water_begin_cm)).or. &
             .not.all(same_real_bits(a%water_end_cm,b%water_end_cm)))return
        endif
      end associate
    enddo
    do i=1,size(self%closed_epochs)
      associate(a=>self%closed_epochs(i),b=>other%closed_epochs(i))
        if(a%node/=b%node.or.a%epoch_id/=b%epoch_id.or.a%source_rule_identity/=b%source_rule_identity)return
        if(.not.all(same_real_bits([a%begin_day,a%end_day,a%reference],[b%begin_day,b%end_day,b%reference])))return
      end associate
    enddo
    same=.true.
  end function material_history_same_values

  integer(int64) function material_history_payload_bytes(self) result(bytes)
    class(macropore_material_history_t),intent(in)::self
    integer::i
    ! Logical payload, excluding allocatable descriptors/compiler padding.
    bytes=3_int64*(storage_size(0)/8)+5_int64*8_int64
    if(self%schema==3)bytes=bytes+8_int64+(storage_size(0)/8)
    if(allocated(self%contact_bottom_domain))bytes=bytes+(storage_size(0)/8)*size(self%contact_bottom_domain,kind=int64)
    if(allocated(self%contact_height_cm))bytes=bytes+8_int64*size(self%contact_height_cm,kind=int64)
    if(allocated(self%activation_epoch))bytes=bytes+8_int64*size(self%activation_epoch,kind=int64)
    if(allocated(self%common_reference))bytes=bytes+8_int64*size(self%common_reference,kind=int64)
    if(allocated(self%matrix_reference_volume_cm))bytes=bytes+8_int64*size(self%matrix_reference_volume_cm,kind=int64)
    if(allocated(self%activation_begin_day))bytes=bytes+8_int64*size(self%activation_begin_day,kind=int64)
    if(allocated(self%patches))bytes=bytes+size(self%patches,kind=int64)*(3_int64*(storage_size(0)/8)+11_int64*8)
    if(allocated(self%closed_epochs))bytes=bytes+size(self%closed_epochs,kind=int64)*((storage_size(0)/8)+5_int64*8)
    if(allocated(self%frames))then
      bytes=bytes+size(self%frames,kind=int64)*((storage_size(0)/8)+6_int64*8)
      do i=1,size(self%frames)
        associate(f=>self%frames(i))
          if(allocated(f%capacity_begin_cm))bytes=bytes+8_int64*size(f%capacity_begin_cm,kind=int64)
          if(allocated(f%capacity_end_cm))bytes=bytes+8_int64*size(f%capacity_end_cm,kind=int64)
          if(allocated(f%wet_lower_begin_cm))bytes=bytes+8_int64*size(f%wet_lower_begin_cm,kind=int64)
          if(allocated(f%wet_lower_end_cm))bytes=bytes+8_int64*size(f%wet_lower_end_cm,kind=int64)
          if(allocated(f%wet_upper_begin_cm))bytes=bytes+8_int64*size(f%wet_upper_begin_cm,kind=int64)
          if(allocated(f%wet_upper_end_cm))bytes=bytes+8_int64*size(f%wet_upper_end_cm,kind=int64)
          if(allocated(f%water_begin_cm))bytes=bytes+8_int64*size(f%water_begin_cm,kind=int64)
          if(allocated(f%water_end_cm))bytes=bytes+8_int64*size(f%water_end_cm,kind=int64)
        end associate
      enddo
    endif
  end function material_history_payload_bytes

end module mod_macropore_continuation_state
