submodule(mod_macropore_pooled_point_source) mod_macropore_pooled_potential_partition
  implicit none
  type::phi_panel_t
    integer::chart=0,depth=0
    real(real128)::left=0,right=0,value(2)=0,error(2)=0
  end type
  real(real128),parameter::gx(14)=[ &
    -.986283808696812338841597266704052801676091407239_real128, &
    -.928434883663573517336391139377874264477039210410_real128, &
    -.827201315069764993189794742650394961039701101475_real128, &
    -.687292904811685470148019803019334137538401212747_real128, &
    -.515248636358154091965290718551188662308885282569_real128, &
    -.319112368927889760435671824168475466834261203534_real128, &
    -.108054948707343662066244650219834747611951605474_real128, &
     .108054948707343662066244650219834747611951605474_real128, &
     .319112368927889760435671824168475466834261203534_real128, &
     .515248636358154091965290718551188662308885282569_real128, &
     .687292904811685470148019803019334137538401212747_real128, &
     .827201315069764993189794742650394961039701101475_real128, &
     .928434883663573517336391139377874264477039210410_real128, &
     .986283808696812338841597266704052801676091407239_real128]
  real(real128),parameter::gw(14)=[ &
    .0351194603317518630318328761381917806197056092771_real128, &
    .0801580871597602098056332770628543095836977853946_real128, &
    .121518570687903184689414809072476625956669345690_real128, &
    .157203167158193534569601938623842156605668037337_real128, &
    .185538397477937813741716590125157036248922602937_real128, &
    .205198463721295603965924065661218055710339061309_real128, &
    .215263853463157790195876443316260035274997558054_real128, &
    .215263853463157790195876443316260035274997558054_real128, &
    .205198463721295603965924065661218055710339061309_real128, &
    .185538397477937813741716590125157036248922602937_real128, &
    .157203167158193534569601938623842156605668037337_real128, &
    .121518570687903184689414809072476625956669345690_real128, &
    .0801580871597602098056332770628543095836977853946_real128, &
    .0351194603317518630318328761381917806197056092771_real128]
contains
  module procedure partition_owned_pooled_potential
    call potential_worker(owner,candidate,config,physical,node,excess_tolerance,result)
  end procedure
  module procedure evaluate_owned_pooled_potential
    type(pooled_potential_partition_report_t)::partition
    call potential_worker(owner,candidate,config,physical,node,min(1.e-17_real128,flux_tolerance/8),partition,flux_tolerance,result)
  end procedure
  subroutine potential_worker(owner,candidate,config,physical,node,excess_tolerance,result,flux_tolerance,flux)
    type(pooled_point_source_owner_t),intent(inout)::owner
    type(macropore_continuation_state_t),intent(in)::candidate
    type(macropore_history_reference_config_t),intent(in)::config
    type(macropore_material_exchange_request_t),intent(in)::physical
    integer,intent(in)::node
    real(real128),intent(in)::excess_tolerance
    type(pooled_potential_partition_report_t),intent(out)::result
    real(real128),intent(in),optional::flux_tolerance
    type(pooled_potential_report_t),intent(out),optional::flux
    type(reference_disc_t)::geom_a(2),geom_b(2),geom_c(2),geom_d(2),Rmax(2),wall(2),bulk(2),head(2)
    type(reference_disc_t)::deficit,range,sm,height,cs,moisture,w0,w1,z0,t
    type(pooled_potential_region_t)::regions(256),pending(256),first,second,old
    type(reference_disc_t)::cached_root(512),cached_window(512)
    integer(int64)::used_slots(8)
    logical::ok,proved
    real(real128)::alpha,mid,total,best,error_by_domain(2),real_rate_bound
    integer::before,fee,domain,n,np,i,index,status,attempts
    integer::nc,nphi,phi_attempts,active_domains(2,2)
    type(reference_disc_t)::chart_lo(2),chart_hi(2),cut(2),integrals(2)
    type(phi_panel_t)::phi_panels(256)

    result=pooled_potential_partition_report_t();before=owner%used
    status=0;attempts=0;n=0;np=0;nc=0;nphi=0;phi_attempts=0
    if(present(flux))flux=pooled_potential_report_t()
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
    enddo
    if(present(flux).and.owner%validated_crossings)then
      call validated_partition(ok,proved)
      if(.not.ok)goto 900
      if(proved)goto 800
    endif
    do domain=1,2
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
800 continue
    ! Price consolidation, final per-region bound scan and result copy
    ! separately. No partial array is exported before these visits fit.
    fee=np+2*(n+np)+1
    if(present(flux))fee=np+n+np
    if(.not.pay(fee))goto 900
    regions(n+1:n+np)=pending(:np);n=n+np
    error_by_domain=0
    do i=1,n
      if(regions(i)%kind==0)error_by_domain(regions(i)%domain)=error_by_domain(regions(i)%domain)+regions(i)%excess_bound
    enddo
    error_by_domain=error_by_domain*(1+8192*epsilon(1._real128))
    if(sum(error_by_domain)>excess_tolerance)then
      status=4;result%stage='partition-final-error';goto 900
    endif
    if(present(flux))then
      call integrate_potential(ok)
      if(.not.ok)goto 900
      status=1;result%stage='potential-complete'
      goto 900
    endif
    allocate(result%regions(n));result%regions=regions(:n)
    result%unresolved_bound=error_by_domain;result%available=.true.;status=1;result%stage='partition-complete'
900 continue
    result%status=status;result%work_used=owner%used-before;result%attempts=attempts
    if(present(flux))then
      flux%status=status;flux%stage=result%stage;flux%work_used=owner%used-before
      flux%regions=n;flux%panels=nphi;flux%panel_attempts=phi_attempts;flux%curve_work=result%curve_work
      flux%validated_crossings=result%validated_crossings;flux%derivative_intervals=result%derivative_intervals
      flux%contractions=result%contractions;flux%derivative_lower=result%derivative_lower;flux%root_bracket=result%root_bracket
    endif
  contains
    subroutine derivative_interval(d,a,b,lower,upper,valid)
      integer,intent(in)::d
      real(real128),intent(in)::a,b
      real(real128),intent(out)::lower,upper
      logical,intent(out)::valid
      type(reference_disc_t)::ra,rb,pa,pb,da,db,ca,cb,wa,wb,za,zb,kappa,fda,fdb,dp
      real(real128)::rlo,rhi,gl,phi_prime,pad
      valid=.false.
      call endpoint(d,a,ra,pa,da,ca,valid,wa);if(.not.valid)return
      call endpoint(d,b,rb,pb,db,cb,valid,wb);if(.not.valid)return
      if(.not.pay(6))then
        valid=.false.;return
      endif
      result%derivative_intervals=result%derivative_intervals+1
      kappa=height*(geom_b(d)*geom_c(d)-geom_a(d)*geom_d(d))
      fda=kappa/(ca*ca);fdb=kappa/(cb*cb)
      za=height*(geom_a(d)+geom_b(d)*(1._real128-ra*ra))/ca
      zb=height*(geom_a(d)+geom_b(d)*(1._real128-rb*rb))/cb
      rlo=max(0._real128,ra%c-ra%r);rhi=rb%c+rb%r
      gl=deficit%c-deficit%r+wa%c-wa%r
      if(.not.all([fda%valid,fdb%valid,za%valid,zb%valid]).or.gl<=0)then
        status=4;valid=.false.;return
      endif
      ! F_t decreases with R because D<0 and capacity increases with R.
      ! Phi and the true reference increment are monotone. These endpoint
      ! ranges therefore enclose the derivative over the whole interval.
      dp=2._real128*bulk(d)*(head(d)-za)+4*rlo*rlo*bulk(d)*fdb
      phi_prime=2*rhi*alpha*reference_disc_upper(pb)*real_rate_bound/gl
      pad=1.e-28_real128*(reference_disc_upper(dp)+phi_prime)
      lower=dp%c-dp%r-phi_prime-pad
      dp=2._real128*bulk(d)*(head(d)-zb)+4*rhi*rhi*bulk(d)*fda
      upper=reference_disc_upper(dp)+pad
      valid=dp%valid.and.all(ieee_is_finite([lower,upper])).and.upper>=lower
      if(.not.valid)status=4
    end subroutine
    subroutine validated_partition(valid,proven)
      logical,intent(out)::valid,proven
      type(current_reference_curve_report_t)::bound
      type(pooled_potential_region_t)::certificate(6),bracket
      type(reference_disc_t)::rr,pa,da,ca,fm,derivative,newton,ra,pb,db,cb
      real(real128)::stack_a(64),stack_b(64),a,b,m,lo,hi,mind,maxd,newlo,newhi,global_min,oldwidth,pad
      integer::d,top,count,j,steps
      valid=.false.;proven=.false.;count=0
      if(.not.pay(1))return
      call bound_current_reference_real_rate(owner%curve,bound,max(0,owner%limit-owner%used))
      owner%used=owner%used+bound%work_used
      if(.not.bound%available)then
        status=bound%status;return
      endif
      real_rate_bound=bound%value+bound%error_allowance
      do d=1,2
        if(.not.pay(1))return
        top=1;stack_a(1)=0;stack_b(1)=1;global_min=huge(1._real128);steps=0
        do while(top>0)
          if(.not.pay(1))return
          a=stack_a(top);b=stack_b(top);top=top-1
          call derivative_interval(d,a,b,lo,hi,valid);if(.not.valid)return
          steps=steps+1
          if(lo>0)then
            global_min=min(global_min,lo)
          else
            ! Bounded proof preflight. Unknown uniqueness retains the old
            ! conservative split algorithm with this actual work charged.
            if(steps>=63.or.top>=62.or.b-a<2._real128**(-32))then
              valid=.true.;return
            endif
            if(.not.pay(2))then
              valid=.false.;return
            endif
            m=(a+b)/2;top=top+1;stack_a(top)=a;stack_b(top)=m
            top=top+1;stack_a(top)=m;stack_b(top)=b
          endif
        enddo
        result%derivative_lower(d)=global_min
        call endpoint(d,0._real128,rr,pa,da,ca,valid);if(.not.valid)return
        call endpoint(d,1._real128,ra,pb,db,cb,valid);if(.not.valid)return
        if(da%c+da%r>=pa%c-pa%r.or.db%c-db%r<=pb%c+pb%r)then
          valid=.true.;return
        endif
        a=0;b=1
        do j=1,64
          call make_region(d,a,b,j,bracket,valid);if(.not.valid)return
          if(bracket%excess_bound<=excess_tolerance/2)exit
          call derivative_interval(d,a,b,mind,maxd,valid);if(.not.valid)return
          mind=max(mind,global_min)
          if(.not.pay(3))then
            valid=.false.;return
          endif
          derivative=Rmax(d)*reference_disc((mind+maxd)/2,(maxd-mind)/2)
          m=(a+b)/2
          call endpoint(d,m,rr,pa,da,ca,valid);if(.not.valid)return
          fm=da-pa;newton=reference_disc(m)-fm/derivative
          if(.not.newton%valid)then
            status=4;valid=.false.;return
          endif
          oldwidth=b-a;pad=1.e-28_real128*max(1._real128,abs(newton%c),newton%r)
          newlo=max(a,newton%c-newton%r-pad);newhi=min(b,newton%c+newton%r+pad)
          if(newhi<newlo)then
            status=4;valid=.false.;return
          endif
          if(newhi-newlo<.9_real128*oldwidth)then
            a=newlo;b=newhi
          else if(fm%c-fm%r>0)then
            b=m
          else if(fm%c+fm%r<0)then
            a=m
          else
            status=4;result%stage='crossing-precision';valid=.false.;return
          endif
          result%contractions(d)=result%contractions(d)+1
        enddo
        if(j>64)then
          status=3;result%stage='crossing-depth';valid=.false.;return
        endif
        result%root_bracket(:,d)=[a,b]
        call make_region(d,0._real128,a,0,certificate(count+1),valid);if(.not.valid)return
        call make_region(d,b,1._real128,0,certificate(count+3),valid);if(.not.valid)return
        ! Strict monotonicity plus the enclosing root interval certifies
        ! whole outer regions even when a rounded endpoint overlaps zero.
        certificate(count+1)%kind=1;certificate(count+3)%kind=2;bracket%kind=0
        if(.not.pay(1))then
          valid=.false.;return
        endif
        certificate(count+2)=bracket;count=count+3
      enddo
      do j=1,count
        if(.not.store_region(certificate(j)))then
          valid=.false.;return
        endif
      enddo
      result%validated_crossings=.true.;proven=.true.;valid=.true.
    end subroutine
    subroutine integrate_potential(valid)
      logical,intent(out)::valid
      type(reference_disc_t)::old_height,old_phi,lower_darcy,z,kappa,span
      type(phi_panel_t)::p,p1,p2
      real(real128)::cut_u(2),maximum,midpoint,all_error,values(2),errors(2)
      integer::d,j,k,which
      valid=.false.;result%stage='potential-support'
      if(.not.pay(4))return
      cut_u=0
      do j=1,n
        if(.not.pay(1))return
        if(regions(j)%kind/=2)cut_u(regions(j)%domain)=max(cut_u(regions(j)%domain),regions(j)%right)
      enddo
      do j=1,n
        if(.not.pay(1))return
        ! This first full implementation admits a contiguous initial Phi
        ! cluster per domain only. Other patterns need their own mapping.
        if(regions(j)%kind==2.and.regions(j)%left<cut_u(regions(j)%domain))then
          status=3;return
        endif
      enddo
      do d=1,2
        if(.not.pay(6))return
        cut(d)=Rmax(d)*cut_u(d)
        old_height=reference_disc(0._real128)
        if(geom_a(d)%c>geom_a(d)%r)old_height=height*geom_a(d)/geom_c(d)
        old_phi=wall(d)*sm*reference_disc_power((deficit+reference_disc( &
          real(owner%current(node)%reference,real128),real(owner%current(node)%error_allowance,real128)))/range,alpha)/4._real128
        lower_darcy=bulk(d)*(head(d)-old_height)
        if(old_height%c>0)then
          if(.not.old_phi%valid.or..not.lower_darcy%valid.or.lower_darcy%c-lower_darcy%r<=reference_disc_upper(old_phi))then
            status=3;result%stage='old-support-max';return
          endif
        endif
        ! Source-bound birth0 support comes from the already paid curve
        ! family certificate. Entire z=0..z(cut) is now certified Darcy.
        z=height*(geom_a(d)+geom_b(d)*(1._real128-cut(d)*cut(d)))/ &
          (geom_c(d)+geom_d(d)*(1._real128-cut(d)*cut(d)))
        if(.not.z%valid.or.z%c-z%r<reference_disc_upper(old_height))then
          status=3;return
        endif
        integrals(d)=bulk(d)*(head(d)*z-z*z/2._real128)
        if(.not.integrals(d)%valid.or.integrals(d)%c<integrals(d)%r)then
          status=4;return
        endif
      enddo
      if(.not.pay(3))return
      active_domains=0
      if(cut(1)%c<=cut(2)%c)then
        chart_lo(1)=reference_disc(0._real128);chart_hi(1)=cut(1)
        chart_lo(2)=cut(1);chart_hi(2)=cut(2);active_domains(2,2)=1
      else
        chart_lo(1)=reference_disc(0._real128);chart_hi(1)=cut(2)
        chart_lo(2)=cut(2);chart_hi(2)=cut(1);active_domains(1,2)=1
      endif
      active_domains(:,1)=1;nc=2
      do k=1,nc
        if(chart_hi(k)%c<=chart_lo(k)%c)then
          status=3;result%stage='phi-chart-family';return
        endif
        call make_phi_panel(k,0._real128,1._real128,0,p,valid)
        if(.not.valid)return
        if(.not.pay(1))then
          valid=.false.;return
        endif
        nphi=nphi+1;phi_panels(nphi)=p
      enddo
      do
        maximum=-1;which=0;all_error=sum(error_by_domain)+sum(integrals%r)
        do j=1,nphi
          if(.not.pay(1))then
            valid=.false.;return
          endif
          all_error=all_error+sum(phi_panels(j)%error)
          if(sum(phi_panels(j)%error)>maximum)then
            maximum=sum(phi_panels(j)%error);which=j
          endif
        enddo
        if(all_error<=flux_tolerance)exit
        if(n+nphi>=256.or.which==0)then
          status=3;result%stage='phi-panel-limit';valid=.false.;return
        endif
        p=phi_panels(which)
        if(p%depth>=64)then
          status=3;result%stage='phi-depth-limit';valid=.false.;return
        endif
        midpoint=(p%left+p%right)/2
        call make_phi_panel(p%chart,p%left,midpoint,p%depth+1,p1,valid)
        if(.not.valid)return
        call make_phi_panel(p%chart,midpoint,p%right,p%depth+1,p2,valid)
        if(.not.valid)return
        if(.not.pay(2))then
          valid=.false.;return
        endif
        phi_panels(which)=p1;nphi=nphi+1;phi_panels(nphi)=p2
      enddo
      ! Two additional node-certificate writes bind both already paid clocks
      ! to the complete source packet. They do not publish physical state.
      result%stage='potential-final-write'
      if(.not.pay(nphi+5))then
        valid=.false.;return
      endif
      values=integrals%c;errors=integrals%r+error_by_domain
      do j=1,nphi
        values=values+phi_panels(j)%value;errors=errors+phi_panels(j)%error
      enddo
      errors=errors+1.e-28_real128*(abs(values)+errors)
      if(.not.all(ieee_is_finite([values,errors])).or.sum(errors)>flux_tolerance)then
        status=4;result%stage='potential-final-error';valid=.false.;return
      endif
      flux%value_cm_per_day=values;flux%error_cm_per_day=errors
      flux%current_reference=owner%current%reference;flux%current_reference_error=owner%current%error_allowance
      flux%available=.true.;valid=.true.
    end subroutine
    subroutine make_phi_panel(ci,a,b,depth,p,valid)
      integer,intent(in)::ci,depth
      real(real128),intent(in)::a,b
      type(phi_panel_t),intent(out)::p
      logical,intent(out)::valid
      type(reference_disc_t)::V,R,delta,span,window,gap,capacity,Fd,value,part,born,head_diff
      type(current_reference_curve_report_t)::bound
      type(root_age_density_input_t)::law
      type(root_age_density_error_t)::law_error
      type(root_age_density_result_t)::density
      real(real128)::mid,radius,width,derivative,moduli(2),upper(2),xx,weight,outer(2),clock_upper
      integer::d,j
      valid=.false.;p=phi_panel_t();p%chart=ci;p%depth=depth;p%left=a;p%right=b
      result%stage='phi-panel';phi_attempts=phi_attempts+1
      if(.not.pay(3))return
      width=b-a;mid=(a+b)/2;radius=width*4.25_real128/4
      span=chart_hi(ci)-chart_lo(ci);V=reference_disc(mid,radius)
      R=chart_lo(ci)+span*V;delta=R*R
      ! A priced positive range is always the fallback, not an available
      ! unbounded quadrature estimate after a branch/work/precision failure.
      do d=1,2
        upper(d)=0
        if(active_domains(d,ci)==0)cycle
        Fd=height*(geom_b(d)*geom_c(d)-geom_a(d)*geom_d(d))/ &
          ((geom_c(d)+geom_d(d))*(geom_c(d)+geom_d(d)))
        value=wall(d)*sm*reference_disc_power((deficit+reference_disc( &
          real(owner%current(node)%reference,real128),real(owner%current(node)%error_allowance,real128)))/range,alpha)*Fd*span
        if(.not.value%valid)then
          status=4;return
        endif
        upper(d)=reference_disc_upper(value)
      enddo
      p%value=upper*width/2;p%error=p%value
      if(.not.room(owner))then
        status=2;return
      endif
      call bound_current_reference_rate(owner%curve,delta%c,delta%r,bound,owner%limit-owner%used)
      owner%used=owner%used+bound%work_used
      if(.not.bound%available)then
        if(bound%status==3)then
          valid=.true.;return
        endif
        status=bound%status;return
      endif
      if(.not.pay(2))return
      derivative=2*reference_disc_upper(R)*reference_disc_upper(span)* &
        (bound%value+bound%error_allowance)*(1+1.e-28_real128)
      ! Positive production and birth>=0 certify0<=window<=trueT4.
      ! The already paid all-history clock therefore supplies the real
      ! anchor interval without an extra current-curve centre query.
      clock_upper=real(owner%current(node)%reference,real128)+real(owner%current(node)%error_allowance,real128)
      clock_upper=clock_upper*(1+128*epsilon(1._real128))
      gap=deficit+reference_disc(clock_upper/2,clock_upper/2+radius*derivative)
      if(.not.gap%valid.or.gap%c<=gap%r)then
        valid=.true.;return
      endif
      R=chart_lo(ci)+span*V;born=1._real128-R*R;moduli=0
      do d=1,2
        if(active_domains(d,ci)==0)cycle
        if(.not.pay(2))then
          valid=.false.;return
        endif
        capacity=geom_c(d)+geom_d(d)*born
        Fd=height*(geom_b(d)*geom_c(d)-geom_a(d)*geom_d(d))/(capacity*capacity)
        value=wall(d)*sm*reference_disc_power(gap/range,alpha)*Fd*span
        if(.not.value%valid)then
          valid=.true.;return
        endif
        moduli(d)=reference_disc_upper(value)*(1+1.e-28_real128)
      enddo
      outer=4*width*moduli*4._real128**(-28)/.75_real128
      p%value=0;p%error=outer
      do j=1,14
        if(.not.pay(1))then
          valid=.false.;return
        endif
        xx=mid+width*gx(j)/2;weight=width*gw(j)/2
        R=chart_lo(ci)+span*xx;born=1._real128-R*R
        call window_at(R,window,valid);if(.not.valid)return
        gap=deficit+window
        do d=1,2
          if(active_domains(d,ci)==0)cycle
          if(.not.pay(3))then
            valid=.false.;return
          endif
          capacity=geom_c(d)+geom_d(d)*born
          Fd=height*(geom_b(d)*geom_c(d)-geom_a(d)*geom_d(d))/(capacity*capacity)
          head_diff=head(d)-height*(geom_a(d)+geom_b(d)*born)/capacity
          law=root_age_density_input_t();law_error=root_age_density_error_t()
          law%wall=real(wall(d)%c,real64);law%smax=physical%sorptivity_max(node);law%alpha=physical%sorptivity_alpha(node)
          law%theta_deficit=real(deficit%c,real64);law%moisture_range=real(range%c,real64);law%gap=real(gap%c,real64)
          law%parallel=physical%parallel_factor(node);law%shape=physical%shape_factor(node)
          law%nominal=physical%nominal_wall_fraction(d,node);law%conductivity=physical%conductivity_cm_per_day(node)
          law%diameter=physical%diameter_cm(node);law%head_difference=real(head_diff%c,real64)
          law%root_age=R%c;law%front_derivative=Fd%c
          law_error%wall=cover(law%wall,wall(d));law_error%theta_deficit=cover(law%theta_deficit,deficit)
          law_error%moisture_range=cover(law%moisture_range,range);law_error%gap=cover(law%gap,gap)
          law_error%head_difference=cover(law%head_difference,head_diff);law_error%root_age=R%r
          law_error%front_derivative=Fd%r
          call evaluate_root_age_density(law,law_error,density,max(0,owner%limit-owner%used))
          owner%used=owner%used+density%work_used
          if(.not.density%available)then
            status=density%status;valid=.false.;return
          endif
          part=reference_disc(real(density%phi,real128),density%phi_error)*span*weight
          p%value(d)=p%value(d)+part%c;p%error(d)=p%error(d)+part%r
        enddo
      enddo
      p%error=p%error+1.e-28_real128*width*(moduli+abs(p%value)+p%error)
      valid=all(ieee_is_finite([p%value,p%error]))
      if(.not.valid)status=4
    end subroutine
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
    subroutine endpoint(d,u,root,phi,darcy,capacity,valid,window_value)
      integer,intent(in)::d
      real(real128),intent(in)::u
      type(reference_disc_t),intent(out)::root,phi,darcy,capacity
      logical,intent(out)::valid
      type(reference_disc_t),intent(out),optional::window_value
      type(reference_disc_t)::window,born,z
      valid=.false.
      if(.not.pay(3))return
      root=Rmax(d)*u
      if(u==0)root=reference_disc(0._real128)
      if(u==1.and.Rmax(d)%c==1.and.Rmax(d)%r==0)root=reference_disc(1._real128)
      call window_at(root,window,valid);if(.not.valid)return
      if(present(window_value))window_value=window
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
  end subroutine
end submodule
