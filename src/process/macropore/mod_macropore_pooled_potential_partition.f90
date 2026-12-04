submodule(mod_macropore_pooled_point_source) mod_macropore_pooled_potential_partition
  implicit none
contains
  module procedure partition_owned_pooled_potential
    type(reference_disc_t)::geom_a(2),geom_b(2),geom_c(2),geom_d(2),Rmax(2),wall(2),bulk(2),head(2)
    type(reference_disc_t)::deficit,range,sm,height,cs,moisture,w0,w1,z0,t
    type(pooled_potential_region_t)::regions(256),pending(256),first,second,old
    type(reference_disc_t)::cached_root(512),cached_window(512)
    integer(int64)::used_slots(8)
    logical::ok
    real(real128)::alpha,mid,total,best,error_by_domain(2)
    integer::before,fee,domain,n,np,i,index,status,attempts
    result=pooled_potential_partition_report_t();before=owner%used
    status=0;attempts=0;n=0;np=0
    if(.not.owner%valid)return
    associate(h=>owner%candidate%material_history)
      fee=3+h%num_nodes+size(h%frames)+size(h%patches)+size(h%closed_epochs)+h%num_nodes*h%num_domains
    end associate
    result%stage='owner-check'
    if(.not.pay(fee))goto 900
    if(.not.owner%candidate%same_values(candidate))then
      result%stage='candidate-owner';goto 900
    endif
    if(.not.same_config(owner%config,config).or..not.same_physical(owner%physical,physical))then
      result%stage='physical-owner';goto 900
    endif
    if(.not.owner%curve_enabled.or.node/=1)then
      status=3;result%stage='curve-family';goto 900
    endif
    if(.not.ieee_is_finite(excess_tolerance).or.excess_tolerance<=0)goto 900
    ! Eight paid occupancy words avoid512unpriced flag initializations.
    ! Root/window entries are read only after their occupancy bit is set.
    if(.not.pay(8))goto 900
    used_slots=0_int64
    result%stage='current-geometry'
    ! Actual source endpoint visits: separate stock and capacity vectors.
    ! Prefix/curve preparation has already bound the original4unit groups.
    if(.not.pay(16))goto 900
    associate(h=>owner%candidate%material_history,f=>owner%candidate%material_history%frames)
      if(h%accepted_day/=4.or.size(f)/=8.or.h%num_nodes/=2.or.h%num_domains/=2)then
        status=3;goto 900
      endif
      do domain=1,2
        w0=reference_disc(real(f(7)%water_begin_cm(domain),real128))+real(f(8)%water_begin_cm(domain),real128)
        w1=reference_disc(real(f(7)%water_end_cm(domain),real128))+real(f(8)%water_end_cm(domain),real128)
        geom_a(domain)=w0-real(f(8)%capacity_begin_cm(domain),real128)
        geom_b(domain)=w1-real(f(8)%capacity_end_cm(domain),real128)-geom_a(domain)
        geom_c(domain)=reference_disc(real(f(7)%capacity_begin_cm(domain),real128))
        geom_d(domain)=reference_disc(real(f(7)%capacity_end_cm(domain),real128))-geom_c(domain)
        t=geom_b(domain)*geom_c(domain)-geom_a(domain)*geom_d(domain)
        if(.not.t%valid.or.t%c<=t%r.or.geom_b(domain)%c<=geom_b(domain)%r.or.geom_d(domain)%c+geom_d(domain)%r>=0)then
          status=3;goto 900
        endif
        if(geom_a(domain)%c>geom_a(domain)%r)then
          Rmax(domain)=reference_disc(1._real128)
        else if(geom_a(domain)%c< -geom_a(domain)%r)then
          Rmax(domain)=reference_disc_power(1._real128+geom_a(domain)/geom_b(domain),.5_real128)
        else
          status=3;goto 900
        endif
        if(.not.Rmax(domain)%valid.or.Rmax(domain)%c<=Rmax(domain)%r)then
          status=4;goto 900
        endif
      enddo
    end associate
    if(.not.pay(12))goto 900
    height=reference_disc(real(physical%height_cm(node),real128))
    range=reference_disc(real(physical%theta_s(node),real128))-real(physical%theta_r(node),real128)
    deficit=reference_disc(real(physical%theta_s(node),real128))-real(physical%theta(node),real128)
    sm=reference_disc(real(physical%sorptivity_max(node),real128));alpha=real(physical%sorptivity_alpha(node),real128)
    cs=reference_disc(0._real128)
    do domain=1,2
      cs=cs+real(candidate%volume_domain_cp(domain,node),real128)
    enddo
    moisture=real(physical%parallel_factor(node),real128)+(1._real128-real(physical%parallel_factor(node),real128))* &
      (1._real128-reference_disc_power(deficit/range,alpha))
    do domain=1,2
      wall(domain)=reference_disc(4._real128)*real(physical%nominal_wall_fraction(domain,node),real128)/ &
        real(physical%diameter_cm(node),real128)*reference_disc_power(1._real128-cs/height,.5_real128)
      bulk(domain)=reference_disc(8._real128)*real(physical%shape_factor(node),real128)* &
        real(physical%nominal_wall_fraction(domain,node),real128)*real(physical%conductivity_cm_per_day(node),real128)/ &
        (reference_disc(real(physical%diameter_cm(node),real128))*real(physical%diameter_cm(node),real128))*moisture
      head(domain)=reference_disc(real(physical%macro_head_bottom_cm(domain,node),real128))-real(physical%matrix_head_cm(node),real128)
      z0=height*(geom_a(domain)+geom_b(domain))/(geom_c(domain)+geom_d(domain))
      ! Positive current top head and positive affine-front derivative prove
      ! monotone nonnegative Darcy coefficient as root age increases.
      t=head(domain)-z0
      if(.not.t%valid.or.t%c<t%r.or..not.wall(domain)%valid.or..not.bulk(domain)%valid)then
        status=3;goto 900
      endif
      call make_region(domain,0._real128,1._real128,0,first,ok)
      if(.not.ok)goto 900
      if(.not.store_region(first))goto 900
    enddo
    result%stage='max-partition'
    do
      total=0;best=-1;index=0
      ! Only unresolved intervals can require refinement. Certified regions
      ! are retained once and never repeatedly scanned as active work.
      do i=1,np
        if(.not.pay(1))goto 900
        result%active_scans=result%active_scans+1
        total=total+pending(i)%excess_bound
        if(pending(i)%excess_bound>best)then
          best=pending(i)%excess_bound;index=i
        endif
      enddo
      total=total*(1+8192*epsilon(1._real128))
      if(total<=excess_tolerance)exit
      if(n+np>=256.or.index==0)then
        status=3;result%stage='partition-panels';goto 900
      endif
      old=pending(index)
      if(old%depth>=64)then
        status=3;result%stage='partition-depth';goto 900
      endif
      mid=(old%left+old%right)/2
      call make_region(old%domain,old%left,mid,old%depth+1,first,ok)
      if(.not.ok)goto 900
      call make_region(old%domain,mid,old%right,old%depth+1,second,ok)
      if(.not.ok)goto 900
      if(.not.pay(1))goto 900
      pending(index)=pending(np);np=np-1
      if(.not.store_region(first))goto 900
      if(.not.store_region(second))goto 900
    enddo
    ! Price consolidation, final per-region bound scan and result copy
    ! separately. No partial array is exported before these visits fit.
    if(.not.pay(np+2*(n+np)+1))goto 900
    regions(n+1:n+np)=pending(:np);n=n+np
    error_by_domain=0
    do i=1,n
      if(regions(i)%kind==0)error_by_domain(regions(i)%domain)=error_by_domain(regions(i)%domain)+regions(i)%excess_bound
    enddo
    error_by_domain=error_by_domain*(1+8192*epsilon(1._real128))
    allocate(result%regions(n));result%regions=regions(:n)
    result%unresolved_bound=error_by_domain;result%available=.true.;status=1;result%stage='partition-complete'
900 continue
    result%status=status;result%work_used=owner%used-before;result%attempts=attempts
  contains
    logical function pay(amount)
      integer,intent(in)::amount
      pay=charge(owner,amount)
      if(.not.pay)status=2
    end function
    logical function store_region(r) result(stored)
      type(pooled_potential_region_t),intent(in)::r
      stored=pay(1)
      if(.not.stored)return
      if(r%kind==0)then
        np=np+1;pending(np)=r
      else
        n=n+1;regions(n)=r
      endif
    end function
    subroutine window_at(root,value,valid)
      type(reference_disc_t),intent(in)::root
      type(reference_disc_t),intent(out)::value
      logical,intent(out)::valid
      type(current_reference_curve_report_t)::r
      type(reference_disc_t)::delta
      integer(int64)::bits(2),key
      integer::slot,j,word,bit
      valid=.false.;value=reference_disc_t()
      if(.not.pay(1))return
      bits=transfer(root%c,bits);key=ieor(bits(1),bits(2))
      key=ieor(key,ishft(key,-27));key=ieor(key,ishft(key,-18));key=ieor(key,ishft(key,-9))
      slot=1+int(iand(key,511_int64))
      do j=1,512
        if(.not.pay(1))return
        result%cache_probes=result%cache_probes+1
        word=1+(slot-1)/64;bit=mod(slot-1,64)
        if(.not.btest(used_slots(word),bit))exit
        if(cached_root(slot)%c==root%c.and.cached_root(slot)%r==root%r)then
          result%cache_hits=result%cache_hits+1
          value=cached_window(slot);valid=.true.;return
        endif
        slot=1+mod(slot,512)
      enddo
      if(j>512)then
        status=3;return
      endif
      delta=root*root
      if(root%c==0.and.root%r==0)delta=reference_disc(0._real128)
      if(root%c==1.and.root%r==0)delta=reference_disc(1._real128)
      if(.not.room(owner))then
        status=2;return
      endif
      call evaluate_current_reference_delta(owner%curve,delta%c,r,owner%limit-owner%used,delta%r)
      owner%used=owner%used+r%work_used
      result%curve_calls=result%curve_calls+1;result%curve_work=result%curve_work+r%work_used
      if(.not.r%available)then
        status=r%status;return
      endif
      value=reference_disc(r%value,r%error_allowance)
      if(.not.pay(1))return
      used_slots(word)=ibset(used_slots(word),bit);cached_root(slot)=root;cached_window(slot)=value;valid=.true.
    end subroutine
    subroutine endpoint(d,u,root,phi,darcy,capacity,valid)
      integer,intent(in)::d
      real(real128),intent(in)::u
      type(reference_disc_t),intent(out)::root,phi,darcy,capacity
      logical,intent(out)::valid
      type(reference_disc_t)::window,born,z
      valid=.false.
      if(.not.pay(3))return
      root=Rmax(d)*u
      if(u==0)root=reference_disc(0._real128)
      if(u==1.and.Rmax(d)%c==1.and.Rmax(d)%r==0)root=reference_disc(1._real128)
      call window_at(root,window,valid);if(.not.valid)return
      born=1._real128-root*root
      capacity=geom_c(d)+geom_d(d)*born
      z=height*(geom_a(d)+geom_b(d)*born)/capacity
      phi=wall(d)*sm*reference_disc_power((deficit+window)/range,alpha)
      darcy=2._real128*root*bulk(d)*(head(d)-z)
      valid=phi%valid.and.darcy%valid.and.capacity%valid
      if(.not.valid)status=4
    end subroutine
    subroutine make_region(d,a,b,depth,r,valid)
      integer,intent(in)::d,depth
      real(real128),intent(in)::a,b
      type(pooled_potential_region_t),intent(out)::r
      logical,intent(out)::valid
      type(reference_disc_t)::ra,rb,pa,pb,da,db,ca,cb,kappa,width
      real(real128)::lower_capacity,fd,bound
      r=pooled_potential_region_t();valid=.false.
      if(.not.pay(1))return
      attempts=attempts+1
      call endpoint(d,a,ra,pa,da,ca,valid);if(.not.valid)return
      call endpoint(d,b,rb,pb,db,cb,valid);if(.not.valid)return
      if(.not.pay(4))then
        valid=.false.;return
      endif
      r%domain=d;r%depth=depth;r%left=a;r%right=b;r%root_left=ra%c;r%root_right=rb%c
      r%root_radius=max(ra%r,rb%r)
      r%phi_lower=pa%c-pa%r;r%phi_upper=pb%c+pb%r
      r%darcy_lower=da%c-da%r;r%darcy_upper=db%c+db%r
      if(r%phi_lower>r%darcy_upper)r%kind=1
      if(r%darcy_lower>r%phi_upper)r%kind=2
      kappa=geom_b(d)*geom_c(d)-geom_a(d)*geom_d(d);lower_capacity=min(ca%c-ca%r,cb%c-cb%r)
      if(lower_capacity<=0.or..not.kappa%valid)then
        status=4;valid=.false.;return
      endif
      fd=reference_disc_upper(height*kappa)/(lower_capacity**2)
      width=Rmax(d)*(b-a)
      bound=reference_disc_upper(width)*fd*max(0._real128,r%darcy_upper-r%phi_lower)
      r%excess_bound=bound*(1+8192*epsilon(1._real128))+ &
        8192*epsilon(1._real128)*reference_disc_upper(width)*max(abs(r%darcy_upper),abs(r%phi_lower))
      valid=ieee_is_finite(r%excess_bound)
      if(.not.valid)status=4
    end subroutine
  end procedure
end submodule
