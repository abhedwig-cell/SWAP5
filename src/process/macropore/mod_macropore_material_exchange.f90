module mod_macropore_material_exchange
  use,intrinsic::iso_fortran_env,only:int64,real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  implicit none
  private

  ! A prepared positive material quadrature at ONE coupled candidate. Runtime
  ! must reconstruct each actual nonlinear birth reference and qualify this
  ! rule. This process does not replace a distributed history by a mean age.
  type,public::macropore_material_point_t
    integer::domain=0,node=0
    integer(int64)::activation_epoch=0
    real(real64)::height_from_bottom_cm=0,weight_cm=0
    real(real64)::wet_birth_day=0,activation_day=0,birth_reference=0
  end type
  type,public::macropore_material_exchange_request_t
    integer::num_domains=0,num_nodes=0
    integer(int64)::physics_identity=0,source_rule_identity=0
    real(real64)::candidate_day=0
    real(real64),allocatable::height_cm(:),diameter_cm(:),theta(:),theta_s(:),theta_r(:)
    real(real64),allocatable::matrix_head_cm(:),conductivity_cm_per_day(:),shape_factor(:)
    real(real64),allocatable::sorptivity_max(:),sorptivity_alpha(:),parallel_factor(:),common_reference(:)
    real(real64),allocatable::nominal_wall_fraction(:,:),capacity_cm(:,:),water_cm(:,:),macro_head_bottom_cm(:,:)
    integer(int64),allocatable::current_epoch(:)
    type(macropore_material_point_t),allocatable::points(:)
  end type
  type,public::macropore_material_exchange_result_t
    logical::valid=.false.
    integer::status=0,work_used=0,sorptivity_winners=0,darcy_winners=0
    real(real64),allocatable::rate_cm_per_day(:,:),sorptivity_potential_cm_per_day(:,:),darcy_potential_cm_per_day(:,:)
  end type
  ! Arithmetic leaf of the existing positive material law. Owners charge one
  ! actual point visit before calling; this is not a source/identity receipt.
  type,public::macropore_material_point_law_t
    real(real64)::wall=0,smax=0,alpha=0,theta_deficit=0,moisture_range=0,age=0,gap=0
    real(real64)::parallel=0,shape=0,nominal=0,conductivity=0,diameter=0,head_difference=0
  end type
  public::evaluate_material_exchange,prepare_owned_material_exchange
  public::evaluate_material_point_law
contains
  subroutine prepare_owned_material_exchange(candidate,template,patch_indices,heights_cm,weights_cm,request,ok, &
      work_used,work_limit)
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_material_exchange_request_t),intent(in)::template
    integer,intent(in)::patch_indices(:)
    real(real64),intent(in)::heights_cm(:),weights_cm(:)
    type(macropore_material_exchange_request_t),intent(out)::request
    logical,intent(out)::ok
    integer,intent(out)::work_used
    integer,intent(in),optional::work_limit
    type(macropore_material_exchange_request_t)::local
    integer::i,j,limit
    ok=.false.;work_used=0;limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.candidate%ready())return
    if(.not.allocated(candidate%material_history))return
    if(template%num_domains/=candidate%num_domains.or.template%num_nodes/=candidate%num_nodes)return
    if(size(patch_indices)/=size(heights_cm).or.size(patch_indices)/=size(weights_cm))return
    if(size(patch_indices)>20000)return
    local=template
    if(allocated(local%points))deallocate(local%points)
    allocate(local%points(size(patch_indices)))
    associate(h=>candidate%material_history)
      if(any(h%activation_epoch==0))return
      local%physics_identity=h%physics_identity;local%source_rule_identity=h%source_rule_identity
      local%candidate_day=h%accepted_day;local%common_reference=h%common_reference;local%current_epoch=h%activation_epoch
      local%capacity_cm=candidate%volume_domain_cp;local%water_cm=candidate%water_domain_cp
      do i=1,size(patch_indices)
        work_used=work_used+1
        if(work_used>limit)return
        j=patch_indices(i)
        if(j<1.or.j>size(h%patches))return
        associate(p=>h%patches(j))
          if(p%disposition/=0)return
          if(.not.all(ieee_is_finite([heights_cm(i),weights_cm(i)])))return
          if(heights_cm(i)<p%support_lower_cm.or.heights_cm(i)>p%support_upper_cm.or.weights_cm(i)<=0)return
          local%points(i)%domain=p%domain;local%points(i)%node=p%node
          local%points(i)%activation_epoch=p%activation_epoch
          local%points(i)%height_from_bottom_cm=heights_cm(i);local%points(i)%weight_cm=weights_cm(i)
          local%points(i)%wet_birth_day=p%wet_birth_day;local%points(i)%activation_day=p%activation_day
          local%points(i)%birth_reference=p%birth_reference
        end associate
      enddo
    end associate
    request=local;ok=.true.
  end subroutine prepare_owned_material_exchange

  subroutine evaluate_material_exchange(request,expected_physics_identity,expected_source_identity,result,work_limit)
    type(macropore_material_exchange_request_t),intent(in)::request
    integer(int64),intent(in)::expected_physics_identity,expected_source_identity
    type(macropore_material_exchange_result_t),intent(out)::result
    integer,intent(in),optional::work_limit
    real(real64),allocatable::rate(:,:),phi_sum(:,:),darcy_sum(:,:),weight_sum(:,:),wet_height(:,:),wall(:,:)
    real(real64)::total,wet,denom,age,gap,phi,darcy,amount
    type(macropore_material_point_law_t)::point_law
    logical::point_ok
    integer::nd,n,limit,i,id,ic,phi_wins,darcy_wins
    result=macropore_material_exchange_result_t();nd=request%num_domains;n=request%num_nodes
    limit=20000;if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or.nd<1.or.n<1)return
    if(min(expected_physics_identity,expected_source_identity)<=0)return
    if(request%physics_identity/=expected_physics_identity.or.request%source_rule_identity/=expected_source_identity)return
    if(.not.ieee_is_finite(request%candidate_day))return
    if(request%candidate_day<0)return
    if(.not.allocated(request%height_cm).or..not.allocated(request%diameter_cm).or. &
       .not.allocated(request%theta).or..not.allocated(request%theta_s).or..not.allocated(request%theta_r).or. &
       .not.allocated(request%matrix_head_cm).or..not.allocated(request%conductivity_cm_per_day).or. &
       .not.allocated(request%shape_factor).or..not.allocated(request%sorptivity_max).or. &
       .not.allocated(request%sorptivity_alpha).or..not.allocated(request%parallel_factor).or. &
       .not.allocated(request%common_reference).or..not.allocated(request%nominal_wall_fraction).or. &
       .not.allocated(request%capacity_cm).or..not.allocated(request%water_cm).or. &
       .not.allocated(request%macro_head_bottom_cm).or..not.allocated(request%points).or. &
       .not.allocated(request%current_epoch))return
    if(size(request%height_cm)/=n.or.size(request%diameter_cm)/=n.or.size(request%theta)/=n.or. &
       size(request%theta_s)/=n.or.size(request%theta_r)/=n.or.size(request%matrix_head_cm)/=n.or. &
       size(request%conductivity_cm_per_day)/=n.or.size(request%shape_factor)/=n.or. &
       size(request%sorptivity_max)/=n.or.size(request%sorptivity_alpha)/=n.or.size(request%parallel_factor)/=n.or. &
       size(request%common_reference)/=n.or.size(request%current_epoch)/=n)return
    if(any(request%current_epoch<=0))return
    if(any(shape(request%nominal_wall_fraction)/=[nd,n]).or.any(shape(request%capacity_cm)/=[nd,n]).or. &
       any(shape(request%water_cm)/=[nd,n]).or.any(shape(request%macro_head_bottom_cm)/=[nd,n]))return
    if(.not.all(ieee_is_finite(request%height_cm)).or..not.all(ieee_is_finite(request%diameter_cm)).or. &
       .not.all(ieee_is_finite(request%theta)).or..not.all(ieee_is_finite(request%theta_s)).or. &
       .not.all(ieee_is_finite(request%theta_r)).or..not.all(ieee_is_finite(request%matrix_head_cm)).or. &
       .not.all(ieee_is_finite(request%conductivity_cm_per_day)).or..not.all(ieee_is_finite(request%shape_factor)).or. &
       .not.all(ieee_is_finite(request%sorptivity_max)).or..not.all(ieee_is_finite(request%sorptivity_alpha)).or. &
       .not.all(ieee_is_finite(request%parallel_factor)).or..not.all(ieee_is_finite(request%common_reference)).or. &
       .not.all(ieee_is_finite(request%nominal_wall_fraction)).or..not.all(ieee_is_finite(request%capacity_cm)).or. &
       .not.all(ieee_is_finite(request%water_cm)).or..not.all(ieee_is_finite(request%macro_head_bottom_cm)))return
    if(any(request%height_cm<=0).or.any(request%diameter_cm<=0).or.any(request%theta_r<0).or. &
       any(request%theta_s>1).or.any(request%theta_s<=request%theta_r).or.any(request%theta<request%theta_r).or. &
       any(request%theta>=request%theta_s).or.any(request%conductivity_cm_per_day<0).or. &
       any(request%shape_factor<0).or.any(request%sorptivity_max<0).or.any(request%sorptivity_alpha<=0).or. &
       any(request%parallel_factor<0).or.any(request%parallel_factor>1).or.any(request%common_reference<0).or. &
       any(request%nominal_wall_fraction<0).or.any(request%nominal_wall_fraction>1).or. &
       any(request%capacity_cm<0).or.any(request%water_cm<0))return
    allocate(rate(nd,n),phi_sum(nd,n),darcy_sum(nd,n),weight_sum(nd,n),wet_height(nd,n),wall(nd,n))
    rate=0;phi_sum=0;darcy_sum=0;weight_sum=0;phi_wins=0;darcy_wins=0
    do ic=1,n
      total=sum(request%capacity_cm(:,ic))
      if(total>=request%height_cm(ic))return
      if(sum(request%nominal_wall_fraction(:,ic))>1.0_real64+4*epsilon(total))return
      wall(:,ic)=4*request%nominal_wall_fraction(:,ic)/request%diameter_cm(ic)*sqrt(1-total/request%height_cm(ic))
      do id=1,nd
        wet=min(request%height_cm(ic),max(0d0,request%macro_head_bottom_cm(id,ic)))
        if(abs(request%water_cm(id,ic)-request%capacity_cm(id,ic)*wet/request%height_cm(ic))>2d-14)return
        wet_height(id,ic)=wet
        if(request%capacity_cm(id,ic)==0)wet_height(id,ic)=0
      enddo
    enddo
    do i=1,size(request%points)
      ! One actual material point query, including point/age validation and
      ! both constitutive potentials. Structural array checks are separate.
      result%work_used=result%work_used+1
      if(result%work_used>limit)then
        result%status=2;return
      endif
      associate(p=>request%points(i))
        id=p%domain;ic=p%node
        if(id<1.or.id>nd.or.ic<1.or.ic>n)return
        if(p%activation_epoch/=request%current_epoch(ic))return
        if(.not.all(ieee_is_finite([p%height_from_bottom_cm,p%weight_cm,p%wet_birth_day, &
             p%activation_day,p%birth_reference])))return
        if(p%weight_cm<=0.or.p%height_from_bottom_cm<0.or.p%height_from_bottom_cm>wet_height(id,ic).or. &
           p%wet_birth_day<0.or.p%activation_day<p%wet_birth_day.or.p%activation_day>=request%candidate_day.or. &
           p%birth_reference<0.or.p%birth_reference>request%common_reference(ic))return
        age=request%candidate_day-p%activation_day
        denom=request%theta_s(ic)-request%theta_r(ic)
        gap=request%theta_s(ic)-request%theta(ic)+request%common_reference(ic)-p%birth_reference
        point_law%wall=wall(id,ic);point_law%smax=request%sorptivity_max(ic);point_law%alpha=request%sorptivity_alpha(ic)
        point_law%theta_deficit=request%theta_s(ic)-request%theta(ic);point_law%moisture_range=denom
        point_law%age=age;point_law%gap=gap;point_law%parallel=request%parallel_factor(ic)
        point_law%shape=request%shape_factor(ic);point_law%nominal=request%nominal_wall_fraction(id,ic)
        point_law%conductivity=request%conductivity_cm_per_day(ic);point_law%diameter=request%diameter_cm(ic)
        point_law%head_difference=request%macro_head_bottom_cm(id,ic)-p%height_from_bottom_cm-request%matrix_head_cm(ic)
        call evaluate_material_point_law(point_law,phi,darcy,point_ok)
        if(.not.point_ok)return
        amount=p%weight_cm*max(phi,darcy)
        if(.not.all(ieee_is_finite([phi,darcy,amount])))return
        rate(id,ic)=rate(id,ic)+amount
        phi_sum(id,ic)=phi_sum(id,ic)+p%weight_cm*phi
        darcy_sum(id,ic)=darcy_sum(id,ic)+p%weight_cm*darcy
        weight_sum(id,ic)=weight_sum(id,ic)+p%weight_cm
        if(phi>=darcy)then
          phi_wins=phi_wins+1
        else
          darcy_wins=darcy_wins+1
        endif
      end associate
    enddo
    if(any(abs(weight_sum-wet_height)>32*epsilon(1d0)*wet_height))return
    if(.not.all(ieee_is_finite(rate)).or..not.all(ieee_is_finite(phi_sum)).or..not.all(ieee_is_finite(darcy_sum)))return
    call move_alloc(rate,result%rate_cm_per_day)
    call move_alloc(phi_sum,result%sorptivity_potential_cm_per_day)
    call move_alloc(darcy_sum,result%darcy_potential_cm_per_day)
    result%sorptivity_winners=phi_wins;result%darcy_winners=darcy_wins
    result%valid=.true.;result%status=1
  end subroutine evaluate_material_exchange
  pure subroutine evaluate_material_point_law(q,phi,darcy,ok)
    type(macropore_material_point_law_t),intent(in)::q
    real(real64),intent(out)::phi,darcy
    logical,intent(out)::ok
    real(real64)::moisture,bulk_darcy
    phi=0;darcy=0;ok=.false.
    if(.not.all(ieee_is_finite([q%wall,q%smax,q%alpha,q%theta_deficit,q%moisture_range,q%age,q%gap, &
        q%parallel,q%shape,q%nominal,q%conductivity,q%diameter,q%head_difference])))return
    if(min(q%wall,q%smax,q%theta_deficit,q%gap,q%shape,q%nominal,q%conductivity)<0)return
    if(min(q%alpha,q%moisture_range,q%age,q%diameter)<=0)return
    if(q%theta_deficit>q%moisture_range.or.q%parallel<0.or.q%parallel>1.or.q%nominal>1)return
    phi=q%wall*q%smax*(q%gap/q%moisture_range)**q%alpha/(2*sqrt(q%age))
    moisture=q%parallel+(1-q%parallel)*(1-(q%theta_deficit/q%moisture_range)**q%alpha)
    ! Original Darcy wall population has no extra sqrt(1-C/H) factor.
    bulk_darcy=8*q%shape*q%nominal*q%conductivity/q%diameter**2*moisture
    darcy=bulk_darcy*q%head_difference
    ok=all(ieee_is_finite([phi,darcy]))
  end subroutine evaluate_material_point_law
end module mod_macropore_material_exchange
