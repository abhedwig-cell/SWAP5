  subroutine try_lower_sat_fd_reuse(self,j,h,theta,k,flux,errors,external,used)
    use mod_b110_source_sink_provider,only:b110_source_sink_provider_t
    class(pooled_material_provider_t),intent(in)::self
    integer,intent(in)::j
    real(real64),intent(in)::h(:),theta(:),k(:)
    real(real64),intent(out)::flux(:),errors(:),external
    logical,intent(out)::used
    type(macropore_standard_storage_view_t)::view
    real(real64),allocatable::heads(:,:),tb(:),kb(:),cb(:),dkb(:),base_increment(:),perturbed_increment(:),water(:,:)
    real(real64)::source(2),sink(2),roots(2)
    real(real64)::dt,delta,add,seepage_depth,rate
    integer::n,i,remaining,view_work,cost
    logical::ok
    used=.false.;flux=0;errors=0;external=0;n=size(h)
    ! This is one FD column in the current provider, never the final source.
    if(n/=2.or.j/=2.or.self%inactive_saturated)return
    if(.not.charge(self,8+n))return
    if(self%saturated_nodes(1).or..not.self%saturated_nodes(2))return
    if(self%accepted%num_domains/=1.or.self%saturated%swsep==1)return
    if(self%request%boundary%bottom_mode/=2)return
    if(associated(self%request%evaluation%root_sink))return
    if(associated(self%request%evaluation%source_sink))then
      select type(provider=>self%request%evaluation%source_sink)
      type is(b110_source_sink_provider_t)
      class default
        return
      end select
    endif
    if(associated(self%request%evaluation%dynamic_top_boundary))return
    if(self%request%boundary%top_mode/=FSI_TOP_MODE_EXPLICIT_FLUX)return
    select type(top=>self%request%evaluation%top_boundary)
    type is(fixed_flux_top_boundary_provider_t)
    class default
      return
    end select
    if(h(1)/=self%work%last_head(1).or.h(2)<0.or.h(2)==self%work%last_head(2))return
    if(any(theta/=self%work%last_theta).or.theta(2)/=self%config%theta_s(2))return
    allocate(tb(n),kb(n),cb(n),dkb(n),base_increment(n),perturbed_increment(n))
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate(self%work%last_head,tb,kb,cb,dkb)
    if(.not.charge(self,2*n))return
    if(any(.not.ieee_is_finite(tb)).or.any(.not.ieee_is_finite(kb)))return
    if(any(tb/=theta).or.any(kb/=k))return
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate_water_content_increment(self%work%last_head, &
      self%request%base_state%pressure_head,tb,self%request%base_state%water_content,base_increment)
    if(.not.charge(self,n))return
    call self%request%evaluation%constitutive%evaluate_water_content_increment(h, &
      self%request%base_state%pressure_head,theta,self%request%base_state%water_content,perturbed_increment)
    if(.not.charge(self,2*n))return
    if(any(.not.ieee_is_finite(base_increment)).or.any(.not.ieee_is_finite(perturbed_increment)))return
    if(any(base_increment/=perturbed_increment))return
    if(sum(self%accepted%material_history%matrix_reference_volume_cm*base_increment)/= &
       self%work%last_matrix_storage_change)return
    source=0;sink=0;roots=0
    if(associated(self%request%evaluation%source_sink))then
      if(.not.charge(self,n))return
      call self%request%evaluation%source_sink%evaluate(h,theta,source,sink)
    endif
    if(any(.not.ieee_is_finite(source)).or.any(.not.ieee_is_finite(sink)))return
    external=self%request%boundary%bottom_flux-self%request%boundary%top_flux
    external=external+sum(source-sink-roots)
    if(external/=self%work%last_external_matrix_rate)return
    dt=self%request%step_duration
    delta=dt*(self%inflow+external)-self%work%last_matrix_storage_change
    if(.not.ieee_is_finite(delta).or.delta<0)return
    water=self%accepted%water_domain_cp
    do i=n,1,-1
      if(.not.charge(self,1))return
      add=min(delta,self%geometry%volume_domain_cp(1,i)-water(1,i))
      water(1,i)=water(1,i)+add;delta=delta-add
    enddo
    if(delta>0)return
    if(.not.allocated(self%work%candidate%material_history))return
    cost=3+n+size(self%work%candidate%material_history%frames)+ &
      size(self%work%candidate%material_history%patches)+size(self%work%candidate%material_history%closed_epochs)
    if(.not.charge(self,cost))return
    if(.not.self%work%candidate%ready())return
    if(.not.charge(self,4))return
    if(self%end_day/=self%accepted%material_history%accepted_day+self%request%step_duration)return
    if(self%work%candidate%material_history%revision/=self%accepted%material_history%revision+1)return
    if(self%work%candidate%material_history%lineage_id/=self%accepted%material_history%lineage_id)return
    if(self%work%candidate%material_history%physics_identity/=self%config%physics_identity.or. &
       self%work%candidate%material_history%physics_identity/=self%accepted%material_history%physics_identity)return
    if(self%work%candidate%material_history%source_rule_identity/=self%config%source_rule_identity.or. &
       self%work%candidate%material_history%source_rule_identity/=self%accepted%material_history%source_rule_identity)return
    if(self%work%candidate%material_history%accepted_day/=self%end_day)return
    if(any(self%work%candidate%material_history%activation_epoch/= &
       self%accepted%material_history%activation_epoch))return
    if(any(water/=self%work%candidate%water_domain_cp))return
    if(any(self%geometry%volume_domain_cp/=self%work%candidate%volume_domain_cp))return
    if(any(self%geometry%dynamic_volume_cp/=self%work%candidate%dynamic_volume_cp))return
    remaining=self%work%limit-self%work%work_used
    if(remaining<=0)then
      if(.not.charge(self,1))return
    endif
    call derive_actual_macropore_contact_view(self%work%candidate,self%geometry%top_node, &
      self%request%parameters%z,self%request%parameters%dz,view,heads,ok,view_work,remaining)
    self%work%work_used=self%work%work_used+view_work
    if(view_work>remaining)then
      call fail(self,2,'work-limit');return
    endif
    if(.not.ok)return
    if(.not.charge(self,1))return
    seepage_depth=self%config%height_cm(2)*(1-view%wet_fraction(1,2))
    call evaluate_signed_saturated_exchange(h(2),heads(1,2),self%config%height_cm(2), &
      view%wet_fraction(1,2)*self%config%height_cm(2),self%config%diameter_cm(2),self%shape(2), &
      self%saturated%horizontal_conductivity(2),self%saturated%wet_wall_conductance(2),self%saturated%swsep,rate,ok, &
      seepage_depth)
    if(.not.ok)return
    flux=self%work%last_flux;errors=self%work%last_error;flux(2)=rate;errors(2)=0
    used=.true.
  end subroutine
