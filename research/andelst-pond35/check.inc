  subroutine check35(req,r,cap,der)
    type(macropore_rate_bundle_request_t),intent(in)::req
    type(macropore_rate_bundle_result_t),intent(in)::r
    type(macropore_exchange_derivative_result_t),intent(in)::der
    real(real64),intent(in)::cap(:)
    type(macropore_rate_bundle_request_t)::p
    type(macropore_rate_bundle_result_t)::plus,minus,broken
    type(macropore_exchange_derivative_result_t)::reject
    integer,save::seen=0
    integer::n,k,id,i,j,l,ord(5),a
    real(real64)::dt,eps,err,errq,errs,errt,signal,signals,avail,share,weight,remaining,dremaining,transfer,dtransfer
    real(real64)::dnet(5),fin(5),df(5),top(5),inflow(5),dtop(5),ds(5),room(5),droom(5),rank(5),plus_stock(5),minus_stock(5)
    real(real64)::column(112),actual(112),direct(5,112),difference(5,112),dtotal(5),top_fd(5),pre(5)
    if(r%limiter%redistributed_total_cm<=0d0.or..not.der%valid)return
    write(0,*)"OBS35",minval(req%unsaturated%pressure_head),maxval(abs(cap)),r%limiter%redistributed_total_cm
    if(minval(req%unsaturated%pressure_head)<0.01d0)return
    seen=seen+1
    if(seen/=1.and.seen/=10.and.seen/=50.and.seen/=100)return
    n=size(cap)
    if(n/=112.or.req%limiter%num_domains/=5)error stop 'fixture'
    dt=req%unsaturated%sorptivity%step_duration
    p=req
    p%limiter%conservative_storage_bounds=.false.
    call evaluate_macropore_exchange_derivative(p,r,cap,reject)
    if(reject%valid)error stop 'legacy must refuse'
    p=req
    p%limiter%minimum_storage_cm(1)=min(p%limiter%maximum_storage_cm(1),p%limiter%accepted_storage_cm(1))
    call evaluate_macropore_exchange_derivative(p,r,cap,reject)
    if(reject%valid)error stop 'insufficient stock'
    broken=r
    broken%limiter%outflow_fraction(1)=0.99d0
    call evaluate_macropore_exchange_derivative(req,broken,cap,reject)
    if(reject%valid)error stop 'limited'
    broken=r
    deallocate(broken%limiter%outflow_fraction)
    call evaluate_macropore_exchange_derivative(req,broken,cap,reject)
    if(reject%valid)error stop 'missing'
    fin=r%limiter%inflow_fraction
    top=req%limiter%potential_top_vertical_cm+req%limiter%potential_top_lateral_cm
    inflow=top+dt*sum(r%saturated%qin_matrix_sat_rate,dim=2)
    pre=req%limiter%maximum_storage_cm-req%limiter%accepted_storage_cm-fin*inflow+ &
        dt*sum(r%qout_unsat_rate+r%qout_sat_rate,dim=2)
    pre(1)=pre(1)+r%rapid%total_amount_cm
    room=min(req%limiter%redistribution_capacity_cm,max(0d0,pre))
    rank=room/req%limiter%maximum_storage_cm
    ord=[1,2,3,4,5]
    do i=1,4
      do j=i+1,5
        if(rank(ord(i))>rank(ord(j)))then
          a=ord(i);ord(i)=ord(j);ord(j)=a
        endif
      enddo
    enddo
    do l=1,2
      eps=merge(1d-4,2.5d-5,l==1)
      err=0d0;errq=0d0;errs=0d0;errt=0d0;signal=0d0;signals=0d0
      do k=1,n
        p=req
        p%unsaturated%pressure_head(k)=req%unsaturated%pressure_head(k)+eps
        call evaluate_macropore_rate_bundle(p,plus)
        p%unsaturated%pressure_head(k)=req%unsaturated%pressure_head(k)-eps
        call evaluate_macropore_rate_bundle(p,minus)
        if(.not.plus%valid.or..not.minus%valid)error stop 'invalid finite difference'
        difference=(plus%qexc_to_matrix_rate-minus%qexc_to_matrix_rate)/(2d0*eps)
        actual=sum(difference,dim=1)
        column=-matmul(der%storage_left,der%storage_right(k,:))
        column(k)=column(k)+der%total_dqdh_node(k)+der%storage_diagonal_restore(k)
        err=max(err,maxval(abs(column-actual)))
        signal=max(signal,maxval(abs(actual)))
        dnet=r%hydraulic_wall_tangent%upper_head(:,k)+r%hydraulic_wall_tangent%lower_head(:,k)- &
          fin*r%hydraulic_wall_tangent%incoming_head(:,k)
        df=0d0
        where(fin>0d0.and.fin<1d0)df=dt*dnet/inflow
        direct=0d0
        do id=1,5
          direct(id,:)=-df(id)*r%saturated%qin_matrix_sat_rate(id,:)
        enddo
        direct(:,k)=direct(:,k)+dnet
        errq=max(errq,maxval(abs(direct-difference)))
        dtop=top*df
        dtotal=dt*sum(direct,dim=2)
        droom=0d0
        where(pre>0d0.and.pre<req%limiter%redistribution_capacity_cm)droom=dtotal-dtop
        remaining=r%limiter%rejected_top_before_redistribution_cm
        dremaining=-sum(dtop)
        weight=1d0
        do i=1,5
          id=ord(i)
          transfer=r%limiter%redistributed_top_cm(id)
          if(transfer>0d0)then
            share=req%limiter%top_domain_fraction(id)/weight
            dtransfer=merge(droom(id),share*dremaining,room(id)<share*remaining)
            dtop(id)=dtop(id)+dtransfer
            dremaining=dremaining-dtransfer
            remaining=max(0d0,remaining-transfer)
          endif
          weight=weight-req%limiter%top_domain_fraction(id)
        enddo
        ds=dtop-dtotal
        plus_stock=plus%limiter%accepted_top_vertical_cm+plus%limiter%accepted_top_lateral_cm
        minus_stock=minus%limiter%accepted_top_vertical_cm+minus%limiter%accepted_top_lateral_cm
        top_fd=(plus_stock-minus_stock)/(2d0*eps)
        errt=max(errt,maxval(abs(dtop-top_fd)))
        plus_stock=plus_stock-dt*sum(plus%qexc_to_matrix_rate,dim=2)
        minus_stock=minus_stock-dt*sum(minus%qexc_to_matrix_rate,dim=2)
        errs=max(errs,maxval(abs(ds-(plus_stock-minus_stock)/(2d0*eps))))
        signals=max(signals,maxval(abs(ds)))
      enddo
      write(0,*)'FD35',seen,eps,dt,r%limiter%redistributed_total_cm,err,errq,errt,errs,signal,signals
    enddo
  end subroutine
