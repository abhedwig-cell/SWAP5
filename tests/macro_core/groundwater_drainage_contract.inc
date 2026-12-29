  subroutine qualify_groundwater_drainage_contract()
    use mod_b111_profile_groundwater_projection,only:b111_profile_groundwater_projection_t, &
      evaluate_b111_profile_groundwater_projection
    type(process_hydraulic_view_t)::view
    type(b111_profile_groundwater_projection_t)::projection
    type(fmr_drainage_response_diagnostics_t)::d
    type(drainage_node_transfer_t)::partition
    type(drainage_distribution_diagnostics_t)::pd
    real(real64)::head0(n),water(n),conductivity(n),cap0(n),dk(n),nodes(1,n),eps,scalar,expected
    real(real64)::last_scalar(2),last_level(2),last_nodes(2,n)
    integer::power,side,k,st
    call write_native(trim(output)//'-before.bin',owner,st);call require(st==0,'read-only drainage origin')
    call fmr_build_committed_process_hydraulic_view(owner,view,ok);call require(ok,'actual own drainage hydraulic view')
    head0=view%pressure_head
    call require(head0(33)>0d0.and.head0(35)>0d0,'selected disappearing embedded unsaturated gap')
    call require(drainage_values(1)==500d0.and.drainage_heads(1)==-75d0,'actual source-backed resistance and channel')
    do power=2,8,2
      eps=10d0**(-power)
      do side=-1,1,2
        k=(side+3)/2
        view%pressure_head=head0;view%pressure_head(34)=side*eps
        call hyd%evaluate(view%pressure_head,water,conductivity,cap0,dk)
        view%water_content=water
        call evaluate_b111_profile_groundwater_projection(p%z,p%node_distance,view%pressure_head,view%ponding_depth,projection)
        call require(projection%valid.and.projection%level_present,'literal original main groundwater projection')
        view%groundwater_level=projection%level_cm
        call evaluate_fmr_drainage_response_bottom_lumped(p%drainage_response_levels,f%drainage_response_controls, &
          view,nodes,d,substep_t1=tstart+.002d0)
        call require(d%status==FMR_DRAIN_BIND_OK,'actual DRAMET3 response')
        scalar=sum(nodes)
        expected=(view%groundwater_level-max(drainage_heads(1),drainage_values(4)))/drainage_values(1)
        call require(abs(scalar-expected)<1d-14,'independent original DRAMET3 equation')
        call distribute_single_level_signed_divdra(p%drainage_trial_distribution,view,scalar,partition,pd)
        call require(pd%status==DRAIN_DIST_OK,'actual original signed DIVDRA partition')
        call require(abs(sum(partition%soil_to_drain_rate)-scalar)<1d-14,'actual partition preserves scalar once')
        last_scalar(k)=scalar;last_level(k)=view%groundwater_level;last_nodes(k,:)=partition%soil_to_drain_rate
        write(*,*)'GROUNDWATER_DRAINAGE_LIMIT ',eps,side,projection%crossing_lower_node, &
          projection%level_cm,scalar,sum(partition%soil_to_drain_rate),pd%water_table_node, &
          partition%soil_to_drain_rate(34),pd%closure_correction
      enddo
      write(*,*)'GROUNDWATER_DRAINAGE_JUMP ',eps,last_level(2)-last_level(1), &
        last_scalar(2)-last_scalar(1),maxval(abs(last_nodes(2,:)-last_nodes(1,:)))
    enddo
    call require(abs(last_scalar(2)-last_scalar(1))>.02d0,'nonvanishing original scalar drainage response jump')
    call write_native(trim(output)//'-after.bin',owner,st);call require(st==0,'read-only owner unchanged after drainage probes')
    write(*,*)'GROUNDWATER_DRAINAGE_TOPOLOGY_CONTRACT_CONFIRMED'
  end subroutine
