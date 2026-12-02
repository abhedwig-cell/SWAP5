! Actual CALCGWL/SATFLOW and extracted original standard IC floor projection.
! One three-cell column, static domain, no top inflow, rapid drainage or shrink.
program storage_floor_probe
  use MOD_arrays
  use MOD_grid
  use variables
  use MOD_gwl,only:calcgwl,no_deltaGWL_warning
  use MOD_swap_mp,only:gwlflcpzo
  use MOD_macropore,only:cdarcy
  use mod_ppa_wu05a6_top_inflow_limiter,only:standard_inflow_limit_request_t, &
    standard_inflow_limit_result_t,evaluate_standard_inflow_limit
  implicit none
  real(8)::fi(macp),fit(madm),fo(madm,macp),fot(madm),volume(macp),volundr
  real(8)::under,water,capacity,level,fraction,accepted,newwater,freewater,Irate,Orate,netfree,netlimited
  real(8)::q12,q23,qtop,qbottom,r2free,r2limited,kvertical,c2
  real(8)::endlevel,lo,hi,mid,res,head1,head2,head3,target,amount,balance(3),projected(3),newfree,newlimited
  real(8)::fractionin,fractionout,satfraction
  real(8)::typedwater,typed_in,typed_out
  logical::upper_case=.false.
  integer::i,k,mode
  external::volundr
  no_deltaGWL_warning=.true.;numnod=3;dz=2d0;disnod=2d0
  do i=1,numnod
    z(i)=-(i-.5d0)*dz(i);zbotcp(i)=-i*dz(i)
  enddo
  disnod(1)=1d0;disnod(numnod+1)=1d0
  volume=0d0;volume(1:numnod)=.02d0*dz(1:numnod);capacity=sum(volume)
  level=-2.5d0;water=.02d0*(level+6d0);thetas=.45d0;theta=thetas
  do mode=1,3
    if(mode==1)then
      h=.01d0
    else if(mode==2)then
      h=0d0;h(1:numnod)=-z(1:numnod)
    else
      ! Positive saturated heads with the middle finite-volume balance solved
      ! exactly for unprojected actual source Darcy exchange. The boundary
      ! face flows below then close the first/last matrix balances too.
      h=.01d0;kvertical=ksatfit(1)/2d0;c2=.75d0*cdarcy(2,2)
      h(2)=(kvertical*(h(1)+h(3))+c2*(level-z(2)))/(2*kvertical+c2)
    endif
    call calcgwl()
    under=min(volundr(gwlflcpzo,-6d0,numnod,volume),capacity)
    do k=2,5
      dt=10d0**(-k);fi=0d0;fit=0d0;fo=0d0;fot=0d0
      call SATFLOW(0,2,numnod,1,gwlflcpzo,2,.75d0,level,fi,fit,fo,fot)
      call SATFLOW(1,2,numnod,1,gwlflcpzo,2,.75d0,level,fi,fit,fo,fot)
      call SATFLOW(2,2,numnod,1,gwlflcpzo,2,.75d0,level,fi,fit,fo,fot)
      call original_floor_projection(water,under,fit(2),fot(2),dt,fraction,newwater)
      Irate=fit(2)/dt;Orate=fot(2)/dt;netfree=Irate-Orate;netlimited=(newwater-water)/dt
      freewater=water+fit(2)-fot(2);accepted=fraction*Orate
      q12=ksatfit(1)*(1d0+(h(1)-h(2))/2d0)
      q23=ksatfit(1)*(1d0+(h(2)-h(3))/2d0)
      qtop=q12-(fo(2,1)-fi(1))/dt;qbottom=q23+(fo(2,3)-fi(3))/dt
      r2free=q12-q23+(fo(2,2)-fi(2))/dt
      r2limited=q12-q23+(fraction*fo(2,2)-fi(2))/dt
      ! The ordinary documented0..capacity bound is strictly inactive.
      if(freewater<=0d0.or.freewater>=capacity)error stop 'Ordinary stock bound active in discriminator'
      write(*,'(I3,1X,*(ES25.16E3,1X))')mode,dt,gwlflcpzo,under,water,Irate,Orate,fraction,accepted, &
        netfree,netlimited,newwater,freewater,capacity,h(2),r2free,r2limited,qtop,qbottom,netfree-(qtop-qbottom)
    enddo
  enddo
  ! Full instantaneous saturated finite-volume pressure response with fixed
  ! Neumann face flows from the balanced state above. Macro water is implicit
  ! through the common endpoint level; the matrix has zero saturated storage
  ! change. This is a declared reduced source-derived coupled benchmark.
  qtop=.2438415d0;qbottom=.3561625d0;target=qbottom-qtop
  do k=3,5
    dt=10d0**(-k);endlevel=level-target*dt/.02d0
    lo=.005d0;hi=.01d0
    call endpoint(lo,res)
    if(res<=0d0)error stop 'Positive coupled lower bracket'
    call endpoint(hi,res)
    if(res>=0d0)error stop 'Positive coupled upper bracket'
    do i=1,64
      mid=(lo+hi)/2d0;call endpoint(mid,res)
      if(res>0d0)then
        lo=mid
      else
        hi=mid
      endif
    enddo
    mid=(lo+hi)/2d0;call endpoint(mid,res)
    if(minval(h(1:numnod))<=0d0)error stop 'Coupled saturated state domain'
    under=min(volundr(gwlflcpzo,-6d0,numnod,volume),capacity)
    call original_floor_projection(water,under,fit(2),fot(2),dt,fraction,newlimited)
    newfree=.02d0*(endlevel+6d0)
    q12=ksatfit(1)*(1d0+(h(1)-h(2))/2d0);q23=ksatfit(1)*(1d0+(h(2)-h(3))/2d0)
    balance=[qtop-q12,q12-q23,q23-qbottom]+(fo(2,1:3)-fi(1:3))/dt
    projected=[qtop-q12,q12-q23,q23-qbottom]+(fraction*fo(2,1:3)-fi(1:3))/dt
    amount=newfree-water-fit(2)+fot(2)
    if(maxval(abs(balance))>1d-13.or.abs(amount)>1d-14)error stop 'Coupled native point-law inventories'
    if(newfree<=0d0.or.newfree>=capacity)error stop 'Coupled ordinary stock bound active'
    write(*,'(A,1X,*(ES25.16E3,1X))')'COUPLED',dt,h(1:3),endlevel,gwlflcpzo,under,water,newfree,newlimited, &
      fit(2)/dt,fot(2)/dt,balance,projected,amount,newfree-water-fit(2)+fraction*fot(2),qtop,qbottom
    call typed_capacity(water,capacity,fit(2),fot(2),typed_in,typed_out,typedwater)
    if(typed_in/=1d0.or.typed_out/=1d0.or.abs(typedwater-newfree)>1d-14)error stop 'Typed finite-Darcy lower composition'
    write(*,'(A,1X,*(ES25.16E3,1X))')'TYPED',1d0,dt,typed_in,typed_out,typedwater,newfree,typedwater-newfree
  enddo
  ! Companion only-groundwater-inflow ceiling, with the same positive-head
  ! saturated finite-volume reduction. Top/low boundary face flows are fixed
  ! from its initial balanced source state. Ordinary capacity still inactive.
  upper_case=.true.;level=-.5d0;water=.02d0*(level+6d0)
  h(1)=.01d0;h(3)=10d0;c2=.04d0;kvertical=.125d0
  h(2)=(kvertical*(h(1)+h(3))+c2*(level-z(2)))/(2*kvertical+c2)
  q12=.25d0*(1d0+(h(1)-h(2))/2d0);q23=.25d0*(1d0+(h(2)-h(3))/2d0)
  qtop=q12-.04d0*.75d0*(level-z(1)-h(1));qbottom=q23+.04d0*(level-z(3)-h(3))
  target=qbottom-qtop
  do k=3,5
    dt=10d0**(-k);endlevel=level-target*dt/.02d0
    lo=.005d0;hi=.1d0
    call endpoint(lo,res)
    if(res<=0d0)error stop 'Positive upper-limit lower bracket'
    call endpoint(hi,res)
    if(res>=0d0)error stop 'Positive upper-limit upper bracket'
    do i=1,64
      mid=(lo+hi)/2d0;call endpoint(mid,res)
      if(res>0d0)then
        lo=mid
      else
        hi=mid
      endif
    enddo
    call endpoint((lo+hi)/2d0,res)
    under=min(volundr(gwlflcpzo,-6d0,numnod,volume),capacity)
    call original_standard_projection(water,under,capacity,fit(2),fot(2),dt,fractionin,fractionout,newlimited)
    newfree=.02d0*(endlevel+6d0)
    q12=.25d0*(1d0+(h(1)-h(2))/2d0);q23=.25d0*(1d0+(h(2)-h(3))/2d0)
    balance=[qtop-q12,q12-q23,q23-qbottom]+(fo(2,1:3)-fi(1:3))/dt
    projected=[qtop-q12,q12-q23,q23-qbottom]+(fractionout*fo(2,1:3)-fractionin*fi(1:3))/dt
    amount=newfree-water-fit(2)+fot(2)
    if(maxval(abs(balance))>1d-13.or.abs(amount)>1d-14)error stop 'Upper-limit coupled native inventories'
    if(newfree<=0d0.or.newfree>=capacity)error stop 'Upper-limit ordinary stock bound active'
    write(*,'(A,1X,*(ES25.16E3,1X))')'UPPER',dt,h(1:3),endlevel,gwlflcpzo,under,water,newfree,newlimited, &
      fit(2)/dt,fot(2)/dt,fractionin,fractionout,balance,projected,amount, &
      newfree-water-fractionin*fit(2)+fractionout*fot(2),qtop,qbottom
    call typed_capacity(water,capacity,fit(2),fot(2),typed_in,typed_out,typedwater)
    if(typed_in/=1d0.or.typed_out/=1d0.or.abs(typedwater-newfree)>1d-14)error stop 'Typed finite-Darcy upper composition'
    write(*,'(A,1X,*(ES25.16E3,1X))')'TYPED',2d0,dt,typed_in,typed_out,typedwater,newfree,typedwater-newfree
  enddo
  call typed_capacity(.07d0,.12d0,0d0,.2d0,typed_in,typed_out,typedwater)
  if(abs(typedwater)>1d-14.or.abs(typed_out-.35d0)>1d-14)error stop 'Typed genuine empty bound'
  write(*,'(A,1X,*(ES25.16E3,1X))')'TYPED',3d0,0d0,typed_in,typed_out,typedwater,0d0,typedwater
  call typed_capacity(.07d0,.12d0,.2d0,0d0,typed_in,typed_out,typedwater)
  if(abs(typedwater-.12d0)>1d-14.or.abs(typed_in-.25d0)>1d-14)error stop 'Typed genuine full bound'
  write(*,'(A,1X,*(ES25.16E3,1X))')'TYPED',4d0,0d0,typed_in,typed_out,typedwater,.12d0,typedwater-.12d0
contains
  subroutine typed_capacity(old,cap,incoming,outgoing,fin,fout,newwater)
    real(8),intent(in)::old,cap,incoming,outgoing
    real(8),intent(out)::fin,fout,newwater
    type(standard_inflow_limit_request_t)::request
    type(standard_inflow_limit_result_t)::result
    request%num_domains=1
    request%accepted_storage_cm=[old];request%maximum_storage_cm=[cap];request%minimum_storage_cm=[0d0]
    request%potential_top_vertical_cm=[0d0];request%potential_top_lateral_cm=[0d0]
    request%potential_interflow_sat_cm=[0d0];request%potential_matrix_sat_cm=[incoming]
    request%potential_outflow_cm=[outgoing];request%redistribution_capacity_cm=[max(0d0,cap-old)]
    request%top_domain_fraction=[1d0]
    call evaluate_standard_inflow_limit(request,result)
    if(.not.result%valid)error stop 'Existing typed capacity limiter refused'
    fin=result%inflow_fraction(1);fout=result%outflow_fraction(1)
    newwater=old+result%accepted_matrix_sat_cm(1)-fout*outgoing
  end subroutine
  subroutine endpoint(first,residual)
    real(8),intent(in)::first
    real(8),intent(out)::residual
    real(8)::upperface,middleface
    h(1)=first
    if(upper_case)then
      upperface=qtop+.02d0*(endlevel+2d0)*(endlevel+1d0-first)
      h(2)=first+2d0-8d0*upperface
      middleface=upperface+.04d0*(endlevel+3d0-h(2))
    else
      upperface=qtop-.04d0*first*(first+1d0)
      h(2)=first+2d0-8d0*upperface
      middleface=upperface+.02d0*(endlevel+4d0)*(endlevel+3d0-h(2))
    endif
    h(3)=h(2)+2d0-8d0*middleface
    if(minval(h(1:numnod))<=0d0)error stop 'Positive coupled native query box'
    call calcgwl()
    fi=0d0;fit=0d0;fo=0d0;fot=0d0
    if(upper_case)then
      satfraction=(endlevel+2d0)/2d0
      call SATFLOW(0,2,numnod,1,gwlflcpzo,1,satfraction,endlevel,fi,fit,fo,fot)
      call SATFLOW(1,2,numnod,1,gwlflcpzo,1,satfraction,endlevel,fi,fit,fo,fot)
      call SATFLOW(2,2,numnod,1,gwlflcpzo,1,satfraction,endlevel,fi,fit,fo,fot)
    else
      satfraction=(endlevel+4d0)/2d0
      call SATFLOW(0,2,numnod,1,gwlflcpzo,2,satfraction,endlevel,fi,fit,fo,fot)
      call SATFLOW(1,2,numnod,1,gwlflcpzo,2,satfraction,endlevel,fi,fit,fo,fot)
      call SATFLOW(2,2,numnod,1,gwlflcpzo,2,satfraction,endlevel,fi,fit,fo,fot)
    endif
    residual=(fot(2)-fit(2))/dt-target
  end subroutine
end program
