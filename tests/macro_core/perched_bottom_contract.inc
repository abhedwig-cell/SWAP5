  subroutine qualify_perched_bottom_contract()
    use mod_ppa_wu05a16_inner_macropore_provider,only:ppa_wu05a16_inner_macropore_provider_t
    use mod_macropore_standard_rate_adapter,only:matrix_saturated_zone_view_t,matrix_perched_zone_view_t, &
      derive_matrix_saturated_zone_view,derive_matrix_perched_zone_view
    use mod_soil_water_solver_contract,only:soil_water_physical_state_t
    type(ppa_wu05a16_inner_macropore_provider_t)::provider
    type(ppa_wu05a16_inner_macropore_provider_t)::unmasked,corrected
    type(soil_water_physical_state_t)::matrix
    type(matrix_saturated_zone_view_t)::ordinary
    type(matrix_perched_zone_view_t)::perched
    real(real64)::head(n),water(n),conductivity(n),cap0(n),dconductivity(n),flux(n),threshold,spacing,boundary
    real(real64)::offsets(10)=[-1d-2,1d-2,-1d-4,1d-4,-1d-6,1d-6,-1d-8,1d-8,0d0,0d0]
    real(real64)::values(10),local_phase_values(10),corrected_values(10)
    real(real64)::reference_flux(n),oracle,conductance,mobility,deficit,hmp
    real(real64)::corrected_flux(n),minus_flux(n),plus_flux(n),local_derivative(n),predicted(n),fd(n),expected
    real(real64),allocatable::left(:,:),right(:,:),restore(:)
    integer::column_fd
    logical::derivative_ok,active
    integer::ic,st
    call write_native(trim(output)//'-before.bin',owner,st);call require(st==0,'frozen contract accepted origin')
    call owner%snapshot(snapshot,available);call require(available,'frozen original authority snapshot')
    select type(q=>snapshot)
    class is(fmr_b110_physical_state_t)
      call hyd%evaluate(q%pressure_head,water,conductivity,cap0,dconductivity)
      call evaluate_macropore_geometry(p%macropore%geometry,q%macropore%dynamic_volume_cp,geometry)
      call require(geometry%valid,'frozen original geometry')
      call provider%configure(q%macropore,geometry,p%macropore%rate_template,o_z,o_dz,.001d0, &
        q%ponding_depth,q%groundwater_level,ok,geometry_config=p%macropore%geometry, &
        shrinkage=p%macropore%shrinkage,accepted_matrix_theta=q%water_content, &
        matrix_area_fraction=p%macropore%matrix_area_fraction,bottom_boundary_mode=p%bottom_mode)
      call require(ok,'frozen actual provider configuration')
      provider%rate_template%unsaturated%conductivity=conductivity
      unmasked=provider;unmasked%rate_template%perched_detection_enabled=.false.
      corrected=provider;corrected%rate_template%consistent_matrix_phase=.true.
      corrected%perched_jacobian_enabled=.true.
      call require(provider%accepted_view%wet_fraction(5,33)==1d0,'predeclared domain5full wet wall')
      conductance=p%macropore%rate_template%unsaturated%shape_factor*8d0* &
        p%macropore%rate_template%unsaturated%sorptivity%domain_fraction(5,33)*o_dz(33)* &
        conductivity(33)/p%macropore%rate_template%unsaturated%sorptivity%diameter(33)**2
      hmp=provider%accepted_view%water_level_cm(5)-o_z(33)
      matrix%active_nodes=n;allocate(matrix%pressure_head(n),matrix%water_content(n))
      matrix%ponding_depth=q%ponding_depth;matrix%groundwater_level=q%groundwater_level
      spacing=o_z(32)-o_z(33);boundary=o_z(32)-.5d0*o_dz(32)
      threshold=(boundary-o_z(33))*q%pressure_head(32)/(boundary-o_z(33)-spacing)
      offsets(9:10)=-threshold+[-1d-8,1d-8]
      do ic=1,size(offsets)
        head=q%pressure_head;head(33)=threshold+offsets(ic)
        call hyd%evaluate(head,water,conductivity,cap0,dconductivity)
        call provider%evaluate_rate(head,water,flux,ok)
        call unmasked%evaluate_rate(head,water,reference_flux,ok)
        call corrected%evaluate_rate(head,water,corrected_flux,ok)
        deficit=max(0d0,p%macropore%rate_template%unsaturated%sorptivity%theta_s(33)-water(33)) / &
          (p%macropore%rate_template%unsaturated%sorptivity%theta_s(33)- &
           p%macropore%rate_template%unsaturated%sorptivity%theta_r(33))
        mobility=p%macropore%rate_template%unsaturated%sorp_fac_parallel(33)+ &
          (1d0-p%macropore%rate_template%unsaturated%sorp_fac_parallel(33))* &
          (1d0-deficit**p%macropore%rate_template%unsaturated%sorptivity%sorptivity_alpha(33))
        oracle=conductance*max(0d0,hmp-head(33))*mobility
        call require(abs(reference_flux(33)-oracle)<=1d-12,'independent manual Darcy expression with unchanged origin K')
        expected=oracle
        if(head(33)>=0d0)expected=oracle+flux(33)
        call require(abs(corrected_flux(33)-expected)<=1d-12,'corrected local phase and restored original perched infiltration')
        matrix%pressure_head=head;matrix%water_content=water
        call derive_matrix_saturated_zone_view(matrix,o_z,o_dz,ordinary)
        call derive_matrix_perched_zone_view(matrix,p%macropore%rate_template%unsaturated%sorptivity%theta_s, &
          o_z,o_dz,ordinary,p%macropore%rate_template%critical_under_saturated_volume_cm,perched,.true.)
        call require(ordinary%valid.and.perched%valid.and.perched%active,'frozen actual perched views')
        values(ic)=flux(33)
        local_phase_values(ic)=merge(reference_flux(33),flux(33),head(33)<0d0)
        corrected_values(ic)=corrected_flux(33)
        write(*,*)'PERCHED_BOTTOM_FROZEN ',offsets(ic),head(33),water(33),perched%bottom_node, &
          perched%bottom_level_cm,values(ic),threshold
        write(*,*)'PERCHED_BOTTOM_MANUAL ',offsets(ic),oracle,reference_flux(33)
        write(*,*)'PERCHED_BOTTOM_LOCAL_PHASE ',head(33),local_phase_values(ic)
        write(*,*)'PERCHED_BOTTOM_CORRECTED ',head(33),corrected_values(ic)
      enddo
      call require(abs(values(7)-values(8))>1d-4,'retained finite legacy whole-cell mask gap')
      call require(abs(local_phase_values(7)-local_phase_values(8))<1d-8,'negative-head local phase removes geometric gap')
      call require(abs(local_phase_values(9)-local_phase_values(10))>1d-4,'mask-only candidate retains a second h0gap')
      call require(abs(corrected_values(7)-corrected_values(8))<1d-8,'corrected geometric boundary continuity')
      call require(abs(corrected_values(9)-corrected_values(10))<1d-8,'corrected actual full-wet-wall h0limit')
      head=q%pressure_head;head(33)=threshold
      call hyd%evaluate(head,water,conductivity,cap0,dconductivity)
      call corrected%evaluate_storage_coupling(head,water,cap0,local_derivative,active,left,right,restore,derivative_ok)
      call require(derivative_ok,'corrected frozen full tangent available')
      do column_fd=32,33
        head(column_fd)=head(column_fd)+1d-6
        call hyd%evaluate(head,water,conductivity,cap0,dconductivity)
        call corrected%evaluate_rate(head,water,plus_flux,active)
        head(column_fd)=head(column_fd)-2d-6
        call hyd%evaluate(head,water,conductivity,cap0,dconductivity)
        call corrected%evaluate_rate(head,water,minus_flux,active)
        head(column_fd)=head(column_fd)+1d-6
        fd=(plus_flux-minus_flux)/2d-6;predicted=0d0
        predicted(column_fd)=local_derivative(column_fd)+restore(column_fd)
        if(size(left,2)>0)predicted=predicted-matmul(left,right(column_fd,:))
        write(*,*)'PERCHED_BOTTOM_CORRECTED_FD ',column_fd,maxval(abs(fd-predicted)),maxval(abs(fd))
        call require(maxval(abs(fd-predicted))<=1d-7,'corrected complete matrix phase tangent FD')
      enddo
    class default
      error stop 'frozen actual macro owner type'
    end select
    deallocate(snapshot)
    call write_native(trim(output)//'-after.bin',owner,st);call require(st==0,'frozen contract preserves authority')
    write(*,*)'PERCHED_BOTTOM_GAP_REPRODUCED'
  end subroutine
  subroutine qualify_local_phase_limit_contract()
    use mod_ppa_wu05a16_inner_macropore_provider,only:ppa_wu05a16_inner_macropore_provider_t
    type(ppa_wu05a16_inner_macropore_provider_t)::provider
    real(real64)::head(n),water(n),conductivity(n),cap0(n),dk(n),flux(n),eps,values(2),contact,meanhead,bottom,coefficient
    real(real64)::plus_flux(n),minus_flux(n),predicted(n),local_derivative(n),fd(n),branch_head
    real(real64),allocatable::left(:,:),right(:,:),restore(:)
    integer::power,side,k,id,st,column_fd,branch
    logical::derivative_ok,active
    call write_native(trim(output)//'-before.bin',owner,st);call require(st==0,'actual first-day frozen origin')
    call owner%snapshot(snapshot,available);call require(available,'actual first-day snapshot')
    select type(q=>snapshot)
    class is(fmr_b110_physical_state_t)
      call hyd%evaluate(q%pressure_head,water,conductivity,cap0,dk)
      call evaluate_macropore_geometry(p%macropore%geometry,q%macropore%dynamic_volume_cp,geometry)
      call require(geometry%valid,'actual first-day frozen geometry')
      call provider%configure(q%macropore,geometry,p%macropore%rate_template,o_z,o_dz,.002d0, &
        q%ponding_depth,q%groundwater_level,ok,geometry_config=p%macropore%geometry, &
        shrinkage=p%macropore%shrinkage,accepted_matrix_theta=q%water_content, &
        matrix_area_fraction=p%macropore%matrix_area_fraction,bottom_boundary_mode=p%bottom_mode)
      call require(ok,'actual first-day frozen provider')
      provider%rate_template%unsaturated%conductivity=conductivity
      provider%perched_jacobian_enabled=.true.
      write(*,*)'LOCAL_PHASE_LIMIT_ORIGIN ',q%pressure_head(55:59),q%groundwater_level
      do id=1,nd
        contact=provider%accepted_view%wet_fraction(id,57)
        bottom=o_z(57)-.5d0*o_dz(57)
        meanhead=max(0d0,provider%accepted_view%water_level_cm(id)-bottom-.5d0*contact*o_dz(57))
        coefficient=p%macropore%rate_template%unsaturated%shape_factor*8d0* &
          p%macropore%rate_template%unsaturated%sorptivity%domain_fraction(id,57)*o_dz(57)* &
          conductivity(57)/p%macropore%rate_template%unsaturated%sorptivity%diameter(57)**2
        write(*,*)'LOCAL_PHASE_LIMIT_CONTACT ',id,contact,provider%accepted_view%water_level_cm(id), &
          meanhead,max(0d0,provider%accepted_view%water_level_cm(id)-o_z(57)),coefficient, &
          p%macropore%rate_template%matrix_sat%cdarcy(id,57)
      enddo
      do power=2,8,2
        eps=10d0**(-power)
        do side=-1,1,2
          k=(side+3)/2
          head=q%pressure_head;head(57)=side*eps
          call hyd%evaluate(head,water,conductivity,cap0,dk)
          call provider%evaluate_rate(head,water,flux,ok)
          call require(ok,'actual local phase frozen rate')
          values(k)=flux(57)
          write(*,*)'LOCAL_PHASE_LIMIT ',eps,side,head(57),water(57),flux(57)
        enddo
        write(*,*)'LOCAL_PHASE_LIMIT_JUMP ',eps,values(1)-values(2)
      enddo
      if(p%macropore%rate_template%hydraulic_potential_wall)then
        call require(abs(values(1)-values(2))<1d-7,'common hydraulic wall closes actual zero-head gap')
        do branch=1,2
          branch_head=merge(-.01d0,.01d0,branch==1)
          head=q%pressure_head;head(57)=branch_head
          call hyd%evaluate(head,water,conductivity,cap0,dk)
          call provider%evaluate_storage_coupling(head,water,cap0,local_derivative,active,left,right,restore,derivative_ok)
          call require(derivative_ok,'common hydraulic wall full tangent available')
          do column_fd=57,58
            head(column_fd)=head(column_fd)+1d-6
            call hyd%evaluate(head,water,conductivity,cap0,dk)
            call provider%evaluate_rate(head,water,plus_flux,active)
            call require(active,'common hydraulic wall plus frozen rate')
            head(column_fd)=head(column_fd)-2d-6
            call hyd%evaluate(head,water,conductivity,cap0,dk)
            call provider%evaluate_rate(head,water,minus_flux,active)
            call require(active,'common hydraulic wall minus frozen rate')
            head(column_fd)=head(column_fd)+1d-6
            fd=(plus_flux-minus_flux)/2d-6;predicted=0d0
            predicted(column_fd)=local_derivative(column_fd)+restore(column_fd)
            if(size(left,2)>0)predicted=predicted-matmul(left,right(column_fd,:))
            write(*,*)'HYDRAULIC_WALL_FULL_FD ',branch_head,column_fd,maxval(abs(fd-predicted)),maxval(abs(fd))
            call require(maxval(abs(fd-predicted))<=1d-7,'common hydraulic wall rate/stock tangent FD')
          enddo
        enddo
      endif
    class default
      error stop 'actual first-day frozen owner type'
    end select
    deallocate(snapshot)
    call write_native(trim(output)//'-after.bin',owner,st);call require(st==0,'local phase probe leaves owner unchanged')
    write(*,*)'LOCAL_PHASE_LIMIT_CONTRACT_OBSERVED'
  end subroutine
