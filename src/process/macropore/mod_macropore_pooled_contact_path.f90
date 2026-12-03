module mod_macropore_pooled_contact_path
  use,intrinsic::iso_fortran_env,only:real64,real128
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  ! Explicit scratch representation of ONE declared affine capacity/total-water
  ! segment. Capacities must already be supported by the domain geometry law.
  ! No local max(C,W), water redistribution commit, absorption clock or codec.
  integer,parameter,public::CONTACT_PATH_INVALID=0,CONTACT_PATH_AVAILABLE=1
  integer,parameter,public::CONTACT_PATH_WORK_LIMIT=2,CONTACT_PATH_TOPOLOGY_REQUIRED=3
  integer,parameter,public::CONTACT_PATH_INTERVAL_LIMIT=4
  integer,parameter,public::CONTACT_PATH_ROUNDOFF_REQUIRED=5
  type,public::pooled_contact_report_t
    logical::valid=.false.
    integer::status=CONTACT_PATH_INVALID,work_used=0
  end type
  type,public::pooled_contact_path_t
    private
    logical::valid=.false.
    integer::n=0
    real(real64)::begin_day=0,end_day=0
    real(real128)::water0=0,water_change=0
    real(real128),allocatable::height(:),capacity0(:),capacity_change(:),below0(:),below_change(:),cuts(:)
    integer,allocatable::cut_boundary(:)
  contains
    procedure::ready=>path_ready
    procedure::interval_count=>path_interval_count
  end type
  public::build_pooled_contact_path,evaluate_pooled_contact_path,pooled_contact_interval,pooled_contact_crossing
  public::pooled_contact_point_window
  public::pooled_contact_affine_point_coefficients
contains
  pure logical function path_ready(self)
    class(pooled_contact_path_t),intent(in)::self
    path_ready=self%valid
  end function
  pure integer function path_interval_count(self)
    class(pooled_contact_path_t),intent(in)::self
    path_interval_count=0
    if(self%valid)path_interval_count=size(self%cuts)-1
  end function

  subroutine build_pooled_contact_path(begin_day,end_day,height,capacity_begin,capacity_end,water_begin,water_end,path,report,work_limit)
    real(real64),intent(in)::begin_day,end_day,height(:),capacity_begin(:),capacity_end(:),water_begin(:),water_end(:)
    type(pooled_contact_path_t),intent(out)::path
    type(pooled_contact_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(pooled_contact_path_t)::local
    type(pooled_contact_report_t)::checked
    real(real128),allocatable::cuts(:)
    integer,allocatable::boundary(:)
    real(real128)::c0,c1,d0,d1,x,v,checked_capacity,checked_water,checked_height
    integer::n,limit,i,j,count,unique,marker
    logical::above_begin,above_end
    path=pooled_contact_path_t();report=pooled_contact_report_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    n=size(height)
    if(n<1.or.n>20000.or.size(capacity_begin)/=n.or.size(capacity_end)/=n.or. &
       size(water_begin)/=n.or.size(water_end)/=n)return
    if(.not.all(ieee_is_finite([begin_day,end_day])))return
    if(begin_day<0.or.end_day<=begin_day)return
    if(.not.all(ieee_is_finite(height)).or..not.all(ieee_is_finite(capacity_begin)).or. &
       .not.all(ieee_is_finite(capacity_end)).or..not.all(ieee_is_finite(water_begin)).or. &
       .not.all(ieee_is_finite(water_end)))return
    if(any(water_begin<0).or.any(water_end<0).or.any(water_begin>capacity_begin).or.any(water_end>capacity_end))return
    allocate(local%height(n),local%capacity0(n),local%capacity_change(n),local%below0(n),local%below_change(n),cuts(n+2),boundary(n+2))
    local%n=n;local%begin_day=begin_day;local%end_day=end_day
    ! Preserve actual endpoint cell stocks. Repacking a rounded binary64
    ! domain sum could manufacture a capacity excess or erase a tiny pocket.
    local%water0=sum(real(water_begin,real128))
    local%water_change=sum(real(water_end,real128))-local%water0
    c0=0;c1=0;count=2;cuts(1)=0;cuts(2)=1;boundary=0
    above_begin=.false.;above_end=.false.
    do i=n,1,-1
      if(.not.tick())return
      if(height(i)<=0.or.min(capacity_begin(i),capacity_end(i))<0.or. &
         max(capacity_begin(i),capacity_end(i))>=height(i))return
      ! A zero-volume topology may remain absent. Opening/closing a cell needs
      ! an explicit physical topology event, not an invented ratio at C=0.
      if((capacity_begin(i)==0).neqv.(capacity_end(i)==0))then
        report%status=CONTACT_PATH_TOPOLOGY_REQUIRED;return
      endif
      if(capacity_begin(i)>0)then
        if((above_begin.and.water_begin(i)>0).or.(above_end.and.water_end(i)>0))return
        if(water_begin(i)<capacity_begin(i))above_begin=.true.
        if(water_end(i)<capacity_end(i))above_end=.true.
      endif
      local%height(i)=real(height(i),real128);local%capacity0(i)=real(capacity_begin(i),real128)
      local%capacity_change(i)=real(capacity_end(i),real128)-local%capacity0(i)
      local%below0(i)=c0;local%below_change(i)=c1-c0
      c0=c0+real(capacity_begin(i),real128);c1=c1+real(capacity_end(i),real128)
      d0=local%water0-c0;d1=local%water0+local%water_change-c1
      if((d0<0.and.d1>0).or.(d0>0.and.d1<0))then
        x=d0/(d0-d1)
        count=count+1;cuts(count)=x;boundary(count)=i
      endif
    enddo
    if(local%water0>c0.or.local%water0+local%water_change>c1)return
    ! Insertion sort is bounded and explicitly charged. A proposal with too
    ! many crossed cell seams refuses within the unchanged material budget.
    do i=2,count
      v=cuts(i);marker=boundary(i);j=i-1
      do while(j>=1)
        if(.not.tick())return
        if(cuts(j)<=v)exit
        cuts(j+1)=cuts(j);boundary(j+1)=boundary(j);j=j-1
      enddo
      cuts(j+1)=v;boundary(j+1)=marker
    enddo
    unique=1
    do i=2,count
      if(.not.tick())return
      if(cuts(i)/=cuts(unique))then
        unique=unique+1;cuts(unique)=cuts(i);boundary(unique)=boundary(i)
      endif
    enddo
    if(unique-1>256)then
      report%status=CONTACT_PATH_INTERVAL_LIMIT;return
    endif
    local%cuts=cuts(:unique);local%cut_boundary=boundary(:unique);local%valid=.true.
    ! A wide dynamic range must refuse instead of erasing an endpoint pocket
    ! even in real128. Exact binary endpoint stocks are the authority.
    do i=1,n
      do j=0,1
        if(report%work_used==limit)then
          report%work_used=limit+1;report%status=CONTACT_PATH_WORK_LIMIT;return
        endif
        call evaluate_pooled_contact_path(local,i,real(j,real128),checked_capacity,checked_water,checked_height, &
          checked,limit-report%work_used)
        report%work_used=report%work_used+checked%work_used
        if(.not.checked%valid)then
          report%status=checked%status;return
        endif
        if(j==0)then
          if(checked_capacity/=real(capacity_begin(i),real128).or.checked_water/=real(water_begin(i),real128))then
            report%status=CONTACT_PATH_ROUNDOFF_REQUIRED;return
          endif
        else
          if(checked_capacity/=real(capacity_end(i),real128).or.checked_water/=real(water_end(i),real128))then
            report%status=CONTACT_PATH_ROUNDOFF_REQUIRED;return
          endif
        endif
      enddo
    enddo
    path=local
    report%valid=.true.;report%status=CONTACT_PATH_AVAILABLE
  contains
    logical function tick()
      report%work_used=report%work_used+1;tick=report%work_used<=limit
      if(.not.tick)report%status=CONTACT_PATH_WORK_LIMIT
    end function
  end subroutine

  subroutine evaluate_pooled_contact_path(path,node,fraction,capacity,water,wet_height,report,work_limit)
    type(pooled_contact_path_t),intent(in)::path
    integer,intent(in)::node
    real(real128),intent(in)::fraction
    real(real128),intent(out)::capacity,water,wet_height
    type(pooled_contact_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    real(real128)::remaining
    integer::limit,lo,hi,mid,boundary
    report=pooled_contact_report_t();capacity=0;water=0;wet_height=0;limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.path%valid.or.node<1.or.node>path%n)return
    if(.not.ieee_is_finite(fraction))return
    if(fraction<0.or.fraction>1)return
    report%work_used=1
    capacity=path%capacity0(node)+fraction*path%capacity_change(node)
    remaining=path%water0-path%below0(node)+fraction*(path%water_change-path%below_change(node))
    ! This is the exact pooled storage constitutive partition, not a clamp of
    ! a nonlinear residual or an accepted stock. No input state is modified.
    water=min(capacity,max(0._real128,remaining))
    ! A stored seam is the exact pooled-boundary event by construction.
    ! Preserve that identity instead of forming a tiny rounded wet sliver.
    lo=2;hi=size(path%cuts)-1
    do while(lo<=hi)
      report%work_used=report%work_used+1
      if(report%work_used>limit)then
        report%status=CONTACT_PATH_WORK_LIMIT;return
      endif
      mid=(lo+hi)/2
      if(fraction==path%cuts(mid))then
        boundary=path%cut_boundary(mid)
        if(node<boundary)then
          water=0
        else
          water=capacity
        endif
        exit
      else if(fraction<path%cuts(mid))then
        hi=mid-1
      else
        lo=mid+1
      endif
    enddo
    if(capacity>0)wet_height=path%height(node)*water/capacity
    report%valid=.true.;report%status=CONTACT_PATH_AVAILABLE
  end subroutine

  subroutine pooled_contact_interval(path,index,node,left,right,height_left,height_right,direction,report,work_limit)
    type(pooled_contact_path_t),intent(in)::path
    integer,intent(in)::index,node
    real(real128),intent(out)::left,right,height_left,height_right
    integer,intent(out)::direction
    type(pooled_contact_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(pooled_contact_report_t)::part
    real(real128)::capacity,water,middle,remaining,numerator
    integer::limit
    report=pooled_contact_report_t();left=0;right=0;height_left=0;height_right=0;direction=0;limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.path%valid)return
    if(index<1.or.index>=size(path%cuts).or.node<1.or.node>path%n)return
    left=path%cuts(index);right=path%cuts(index+1)
    call evaluate_pooled_contact_path(path,node,left,capacity,water,height_left,part,limit)
    report%work_used=part%work_used
    if(.not.part%valid)then
      report%status=part%status;return
    endif
    if(report%work_used==limit)then
      report%work_used=limit+1;report%status=CONTACT_PATH_WORK_LIMIT;return
    endif
    call evaluate_pooled_contact_path(path,node,right,capacity,water,height_right,part,limit-report%work_used)
    report%work_used=report%work_used+part%work_used
    if(.not.part%valid)then
      report%status=part%status;return
    endif
    report%work_used=report%work_used+1
    if(report%work_used>limit)then
      report%status=CONTACT_PATH_WORK_LIMIT;return
    endif
    middle=(left+right)/2
    capacity=path%capacity0(node)+middle*path%capacity_change(node)
    remaining=path%water0-path%below0(node)+middle*(path%water_change-path%below_change(node))
    if(remaining<=0.or.capacity==0)then
      height_left=0;height_right=0
    else if(remaining>=capacity)then
      height_left=path%height(node);height_right=path%height(node)
    else
      ! Direction follows the rational front derivative, not a difference of
      ! two rounded endpoint heights near a pooled cell seam.
      numerator=(path%water_change-path%below_change(node))*path%capacity0(node)- &
        (path%water0-path%below0(node))*path%capacity_change(node)
      if(numerator>0)direction=1
      if(numerator<0)direction=-1
    endif
    report%valid=.true.;report%status=CONTACT_PATH_AVAILABLE
  end subroutine

  subroutine pooled_contact_affine_point_coefficients(path,node,coefficients,absolute_error,report,work_limit)
    type(pooled_contact_path_t),intent(in)::path
    integer,intent(in)::node
    real(real128),intent(out)::coefficients(4),absolute_error
    type(pooled_contact_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    integer::limit
    report=pooled_contact_report_t();coefficients=0;absolute_error=0;limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.path%valid)return
    if(node<1.or.node>path%n)return
    report%work_used=1
    coefficients=[path%water0-path%below0(node),path%water_change-path%below_change(node), &
      path%capacity0(node),path%capacity_change(node)]
    absolute_error=128._real128*(path%n+1)*epsilon(1._real128)* &
      (abs(path%water0)+abs(path%water_change)+abs(path%below0(node))+ &
       abs(path%below_change(node))+abs(path%capacity0(node))+abs(path%capacity_change(node)))
    report%valid=.true.;report%status=CONTACT_PATH_AVAILABLE
  end subroutine

  subroutine pooled_contact_point_window(path,node,height,last_fraction,first_wet,last_wet,is_wet,report,work_limit,fraction_error)
    ! For an interior material height, wetness is exactly the affine sign
    ! W_D(f)-C_below(f)-height/H*C_node(f)>0. Other-cell seams need no query.
    type(pooled_contact_path_t),intent(in)::path
    integer,intent(in)::node
    real(real128),intent(in)::height,last_fraction
    real(real128),intent(out)::first_wet,last_wet
    logical,intent(out)::is_wet
    type(pooled_contact_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    real(real128),intent(out),optional::fraction_error
    real(real128)::g0,g1,change,c0,scale,guard
    integer::limit
    report=pooled_contact_report_t();is_wet=.false.;first_wet=0;last_wet=0;limit=20000
    if(present(fraction_error))fraction_error=0
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.path%valid)return
    if(node<1.or.node>path%n)return
    if(.not.all(ieee_is_finite([height,last_fraction])))return
    if(height<0.or.height>=path%height(node).or.last_fraction<0.or.last_fraction>1)return
    report%work_used=1;c0=path%capacity0(node)
    if(c0>0)then
      g0=path%water0-path%below0(node)-height/path%height(node)*c0
      change=path%water_change-path%below_change(node)-height/path%height(node)*path%capacity_change(node)
      g1=g0+last_fraction*change
      if(present(fraction_error))then
        ! Conditional real128 summation/sign guard. A caller requesting an
        ! event-time allowance must refuse ambiguous endpoint classification.
        scale=abs(path%water0)+abs(path%below0(node))+height/path%height(node)*c0+ &
          abs(path%water_change)+abs(path%below_change(node))+ &
          height/path%height(node)*abs(path%capacity_change(node))
        guard=(64._real128+4*path%n)*epsilon(1._real128)*scale
        if(min(abs(g0),abs(g1))<=guard)then
          report%status=CONTACT_PATH_ROUNDOFF_REQUIRED;return
        endif
        if(g0*g1<0)fraction_error=4*guard/abs(change)+16*epsilon(1._real128)
      endif
      if(g0>0.or.g1>0)then
        first_wet=0;last_wet=last_fraction
        if(g0<=0)first_wet=-g0/change
        if(g1<=0)last_wet=-g0/change
        is_wet=last_wet>first_wet
      endif
    endif
    report%valid=.true.;report%status=CONTACT_PATH_AVAILABLE
  end subroutine

  subroutine pooled_contact_crossing(path,index,node,height,fraction,day,report,work_limit)
    type(pooled_contact_path_t),intent(in)::path
    integer,intent(in)::index,node
    real(real128),intent(in)::height
    real(real128),intent(out)::fraction,day
    type(pooled_contact_report_t),intent(out)::report
    integer,intent(in),optional::work_limit
    type(pooled_contact_report_t)::part
    real(real128)::a,b,za,zb,denom
    integer::direction,limit
    report=pooled_contact_report_t();fraction=0;day=0;limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000.or..not.ieee_is_finite(height))return
    call pooled_contact_interval(path,index,node,a,b,za,zb,direction,part,limit)
    report%work_used=part%work_used
    if(.not.part%valid)then
      report%status=part%status;return
    endif
    if(direction==0)return
    if(height<min(za,zb).or.height>max(za,zb))return
    if(report%work_used==limit)then
      report%work_used=limit+1;report%status=CONTACT_PATH_WORK_LIMIT;return
    endif
    report%work_used=report%work_used+1
    if(height==za)then
      fraction=a
    else if(height==zb)then
      fraction=b
    else
      denom=path%height(node)*(path%water_change-path%below_change(node))-height*path%capacity_change(node)
      if(denom==0)return
      fraction=(height*path%capacity0(node)-path%height(node)*(path%water0-path%below0(node)))/denom
      if(fraction<a.or.fraction>b)return
    endif
    day=real(path%begin_day,real128)+(real(path%end_day,real128)-real(path%begin_day,real128))*fraction
    report%valid=.true.;report%status=CONTACT_PATH_AVAILABLE
  end subroutine
end module mod_macropore_pooled_contact_path
