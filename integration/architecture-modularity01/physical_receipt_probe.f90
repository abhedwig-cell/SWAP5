module arch_mod04_receipt_fixture
 use,intrinsic::iso_fortran_env,only:real64
 use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_soil_water_solver_contract,only:physical_trial_receipt_provider_t,physical_trial_receipt_t, &
      soil_water_physical_state_t,soil_water_top_boundary_result_t
 implicit none
 integer::observations=0
 real(real64),allocatable::last_head(:),last_water(:)
 type,extends(physical_trial_receipt_provider_t)::receipt_fixture_t
   real(real64),allocatable::base_water(:),width(:)
   real(real64)::source_sum=0.0_real64
   integer::mode=0
 contains
   procedure::evaluate=>evaluate_receipt
 end type
contains
 subroutine evaluate_receipt(self,candidate,top,bottom_flux,step_days,source_rate,sink_rate,root_sink_rate,receipt)
   class(receipt_fixture_t),intent(in)::self
   type(soil_water_physical_state_t),intent(in)::candidate
   type(soil_water_top_boundary_result_t),intent(in)::top
   real(real64),intent(in)::bottom_flux,step_days
   real(real64),intent(in)::source_rate(:),sink_rate(:),root_sink_rate(:)
   type(physical_trial_receipt_t),intent(out)::receipt
   observations=observations+1
   last_head=candidate%pressure_head;last_water=candidate%water_content
   if(self%mode==1)return
   receipt%available=.true.
   if(self%mode==2)then
      receipt%integrated_residual_cm=ieee_value(0.0_real64,ieee_quiet_nan);return
   endif
   if(self%mode==3)then
      receipt%integrated_residual_cm=1.0_real64;return
   endif
   ! Independent finite-volume ledger for this explicit no-ET/no-pond fixture.
   receipt%integrated_residual_cm=sum((candidate%water_content-self%base_water)*self%width) &
        -step_days*(bottom_flux-top%actual_top_flux+sum(source_rate)-sum(sink_rate)-sum(root_sink_rate))
 end subroutine
end module

program arch_mod04_receipt
 use arch_mod04_receipt_fixture
 use,intrinsic::iso_fortran_env,only:int64,real64
 use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use MOD_grid,only:numnod,z,dz,disnod
 use mod_soil_water_solver_contract,only:soil_water_parameter_set_t,soil_water_solve_request_t,soil_water_solve_result_t,SW_SOLVE_CONVERGED,SW_SOLVE_FAILED,SW_SOLVE_RETRY_ADVISED
 use mod_reference_richards_legacy_binding,only:reference_richards_legacy_solver_t,reference_richards_legacy_workspace_t
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_EXPLICIT_FLUX
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t,b110_default_mvg_provider_t,initialize_b110_default_mvg_parameters,bind_b110_default_mvg_provider
 use mod_b110_source_sink_provider,only:b110_source_sink_provider_t,bind_b110_source_sink_provider
 use mod_fixed_flux_top_boundary_provider,only:fixed_flux_top_boundary_provider_t
 use mod_rfm_matrix_source_provider,only:rfm_matrix_source_provider_t,bind_rfm_matrix_source_provider
 use MOD_swap_base,only:g0_swmacro => swmacro,g0_i_instance => i_instance
 use MOD_arrays,only:g1_macp => macp,g1_mabbc => mabbc
 use MOD_params,only:g2_nihil => nihil
 use MOD_grid,only:g3_numnod => numnod,g3_z => z,g3_dz => dz,g3_disnod => disnod
 use variables,only:g4_fldaystart => fldaystart,g4_swbotb => swbotb,g4_runon => runon,g4_epd => epd,g4_reva => reva,g4_pondm1 => pondm1,g4_dt => dt,g4_runots => runots,g4_t1900 => t1900,g4_thetm1 => thetm1,g4_qrot => qrot,g4_swkimpl => swkimpl,g4_swkmean => swkmean,g4_hplate => hplate,g4_swbotb3impl => swbotb3impl,g4_swbotb3resvert => swbotb3resvert,g4_deepgw => deepgw,g4_rimlay => rimlay,g4_sw4 => sw4,g4_qbotab => qbotab,g4_fldtmin => fldtmin,g4_maxit => maxit,g4_maxbacktr => maxbacktr,g4_critdevh2cp => critdevh2cp,g4_critdevh1cp => critdevh1cp,g4_critdevponddt => critdevponddt,g4_dtmin => dtmin,g4_nodgwl => nodgwl,g4_gwlm1 => gwlm1,g4_hm1 => hm1,g4_CritDevBalCp => CritDevBalCp,g4_CritDevBalTot => CritDevBalTot,g4_h => h,g4_theta => theta,g4_kmean => kmean,g4_gwlinp => gwlinp,g4_pond => pond,g4_dtold => dtold,g4_qtop => qtop,g4_qbot => qbot,g4_hbot => hbot,g4_itnumb => itnumb,g4_fllowgwl => fllowgwl,g4_k => k,g4_dimoca => dimoca,g4_numbit => numbit,g4_fldecdt => fldecdt,g4_gwl => gwl
 use MOD_top,only:g6_q0 => q0,g6_flrunoff => flrunoff,g6_ftoph => ftoph,g6_hsurf => hsurf
 use MOD_meteo,only:g7_nraidt => nraidt
 use MOD_snow,only:g10_melt => melt
 use MOD_frost,only:g11_rfcp => rfcp
 use MOD_drain,only:g12_nrlevs => nrlevs,g12_qdra => qdra
 use MOD_irrigation,only:g13_qssdi => qssdi,g13_nird => nird
 use MOD_swap_mp,only:g14_armpss => armpss,g14_frarmtrx => frarmtrx,g14_qexcmpmtx => qexcmpmtx,g14_dfdhmp => dfdhmp,g14_ictopmp => ictopmp,g14_qmplatss => qmplatss,g14_idecmprat => idecmprat,g14_fldecmprat => fldecmprat,g14_fldecMPmbf => fldecMPmbf
 implicit none
 type(receipt_fixture_t),target::receipt
 integer::before_calls
 real(real64),parameter::dt=1e-3_real64,tol=1e-10_real64
 type(soil_water_parameter_set_t),target::params
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::base
 type(rfm_matrix_source_provider_t),target::rfm
 type(fixed_flux_top_boundary_provider_t),target::top
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::w0,w1,w2
 type(soil_water_solve_request_t)::q,q0,q1,q2
 type(soil_water_solve_result_t)::r0,r1,r2
 real(real64),allocatable,target::qdra(:,:),qssdi(:),qrot(:),source(:)
 real(real64),allocatable::cofgen(:,:),h0(:),t0(:)
 real(real64)::cond(numnod),cap(numnod),dkdh(numnod)
 type(soil_water_solve_request_t)::bad
 type(soil_water_solve_result_t)::rejected,retry
 character(len=32)::mode
 integer(kind=1),allocatable::private_before(:),private_after(:)
 integer::i,node
 logical::ok
 allocate(params%z(numnod),params%dz(numnod),params%node_distance(numnod),cofgen(24,numnod))
 params%parameter_set_id=526_int64;params%active_nodes=numnod;params%z=z;params%dz=dz;params%node_distance=disnod(1:numnod)
 cofgen=0.0_real64
 do i=1,numnod
  cofgen(1,i)=0.02_real64;cofgen(2,i)=0.427494_real64;cofgen(3,i)=31.225016_real64
  cofgen(4,i)=0.021659_real64;cofgen(5,i)=0.98087_real64;cofgen(6,i)=1.734737_real64
  cofgen(7,i)=1.0_real64-1.0_real64/cofgen(6,i);cofgen(8,i)=cofgen(4,i);cofgen(10,i)=cofgen(3,i)
  cofgen(11,i)=0.999_real64;cofgen(12,i)=0.99_real64*cofgen(3,i);cofgen(22,i)=-1e6_real64;cofgen(23,i)=1e-12_real64
 end do
 call initialize_b110_default_mvg_parameters(hp,cofgen);call bind_b110_default_mvg_provider(hyd,hp,dt)
 allocate(h0(numnod),t0(numnod));h0=-100.0_real64;call hyd%evaluate(h0,t0,cond,cap,dkdh)
 allocate(qdra(1,numnod),qssdi(numnod),qrot(numnod),source(numnod));qdra=0.0_real64;qssdi=0.0_real64;qrot=0.0_real64;source=0.0_real64
 call bind_b110_source_sink_provider(base,qdra,qssdi,qrot)
 node=max(1,numnod/2);source(node)=0.02_real64
 call bind_rfm_matrix_source_provider(rfm,base,source,ok);if(.not.ok)error stop 'bind'
 q%parameters=>params;q%base_state%active_nodes=numnod
 allocate(q%base_state%pressure_head(numnod),q%base_state%water_content(numnod));q%base_state%pressure_head=h0;q%base_state%water_content=t0
 q%base_state%ponding_depth=0.0_real64;q%base_state%groundwater_level=-200.0_real64
 q%boundary%top_mode=FSI_TOP_MODE_EXPLICIT_FLUX;q%boundary%bottom_mode=7;q%boundary%top_flux=0.0_real64;q%boundary%bottom_head=-100.0_real64
 q%physical%macropore_active=.false.;q%numerical%max_iterations=64;q%numerical%max_backtracking=24
 q%numerical%conductivity_implicit_mode=0;q%numerical%conductivity_mean_method=1;q%numerical%min_step_duration=1e-12_real64
 q%numerical%compartment_balance_tolerance=tol;q%numerical%total_balance_tolerance=tol;q%numerical%head_abs_tolerance=tol
 q%numerical%head_rel_tolerance=tol;q%numerical%ponding_tolerance=tol;q%evaluation%constitutive=>hyd;q%evaluation%top_boundary=>top;q%step_duration=dt
 q0=q;q0%evaluation%source_sink=>base;q1=q;q1%evaluation%source_sink=>rfm;q2=q;q2%evaluation%source_sink=>rfm
 private_before=private_snapshot()
 receipt%base_water=t0;receipt%width=params%dz;receipt%source_sum=sum(source)
 q1%numerical%require_physical_trial_receipt=.true.
 call solver%solve(q1,w1,rejected)
 if(rejected%status/=SW_SOLVE_FAILED.or.rejected%diagnostics%headcalc_calls/=0)error stop 'required receipt absent admitted'
 q1%evaluation%physical_trial_receipt=>receipt
 q1%numerical%physical_trial_receipt_tolerance_cm=tol
 q1%numerical%physical_trial_receipt_polish_iterations=1
 bad=q1;bad%numerical%physical_trial_receipt_tolerance_cm=ieee_value(0.0_real64,ieee_quiet_nan)
 call solver%solve(bad,w1,rejected)
 if(rejected%status/=SW_SOLVE_FAILED.or.observations/=0)error stop 'nonfinite receipt target reached solver'
 call solver%solve(q1,w0,r0)
 if(r0%status/=SW_SOLVE_CONVERGED.or..not.r0%physical_trial_receipt%available)error stop 'actual receipt not converged'
 if(observations<2)error stop 'original extra Newton not observed'
 if(abs(r0%physical_trial_receipt%integrated_residual_cm)>tol)error stop 'physical receipt mass'
 if(any(last_head/=r0%candidate_state%pressure_head).or.any(last_water/=r0%candidate_state%water_content))error stop 'receipt not same candidate'
 if(all(last_water==t0))error stop 'receipt saw unchanged origin'
 do i=1,3
   receipt%mode=i;before_calls=observations;bad=q1
   if(i==3)then
      bad%numerical%max_iterations=4;bad%numerical%physical_trial_receipt_polish_iterations=0
   endif
   call solver%solve(bad,w0,rejected)
   if(rejected%status/=SW_SOLVE_RETRY_ADVISED.or.rejected%diagnostics%headcalc_calls<1)error stop 'receipt rejection not actual'
   if(observations<=before_calls)error stop 'rejected before callback discriminator'
   if(rejected%physical_trial_receipt%available.or.w0%richards%converged_physical_trial_receipt%available)error stop 'stale successful receipt leaked'
   if(any(q1%base_state%pressure_head/=h0).or.any(q1%base_state%water_content/=t0))error stop 'rejection mutated accepted origin'
   receipt%mode=0
   call solver%solve(q1,w0,retry);call solver%solve(q1,w2,r2)
   if(retry%status/=SW_SOLVE_CONVERGED.or.r2%status/=SW_SOLVE_CONVERGED)error stop 'receipt retry failed'
   if(any(transfer(retry%candidate_state%pressure_head,[0_int64],numnod)/=transfer(r2%candidate_state%pressure_head,[0_int64],numnod)))error stop 'receipt retry head leak'
   if(any(transfer(retry%candidate_state%water_content,[0_int64],numnod)/=transfer(r2%candidate_state%water_content,[0_int64],numnod)))error stop 'receipt retry water leak'
 enddo
 bad=q1;nullify(bad%evaluation%physical_trial_receipt)
 bad%numerical%require_physical_trial_receipt=.false.;bad%numerical%physical_trial_receipt_tolerance_cm=0d0
 bad%numerical%physical_trial_receipt_polish_iterations=0;before_calls=observations
 call solver%solve(bad,w0,r1)
 if(r1%status/=SW_SOLVE_CONVERGED.or.r1%physical_trial_receipt%available)error stop 'optional absence failed'
 if(w0%richards%converged_physical_trial_receipt%available.or.observations/=before_calls)error stop 'optional absence reused receipt'
 private_after=private_snapshot()
 if(size(private_before)/=size(private_after).or.any(private_before/=private_after))error stop 'legacy globals changed'
 print '(a)','ARCH_MOD04_REAL_CANDIDATE_RECEIPT_REJECTION_RETRY_AND_OPTIONAL_RESET=PASS'
 print '(a,i0)','ACTUAL_RECEIPT_OBSERVATIONS=',observations
 print '(a,es24.16)','INDEPENDENT_PHYSICAL_RESIDUAL_CM=',r0%physical_trial_receipt%integrated_residual_cm
contains
 function private_snapshot() result(bytes)
  integer(kind=1),allocatable::bytes(:)
  integer::unit,extent
  open(newunit=unit,status='scratch',access='stream',form='unformatted')
  write(unit) g0_swmacro,g0_i_instance,g1_macp,g1_mabbc,g2_nihil,g3_numnod,g3_z,g3_dz,g3_disnod,g4_fldaystart,g4_swbotb,g4_runon,g4_epd,g4_reva,g4_pondm1,g4_dt,g4_runots,g4_t1900,g4_thetm1,g4_qrot,g4_swkimpl,g4_swkmean,g4_hplate,g4_swbotb3impl,g4_swbotb3resvert,g4_deepgw,g4_rimlay,g4_sw4,g4_qbotab,g4_fldtmin,g4_maxit,g4_maxbacktr,g4_critdevh2cp,g4_critdevh1cp,g4_critdevponddt,g4_dtmin,g4_nodgwl,g4_gwlm1,g4_hm1,g4_CritDevBalCp,g4_CritDevBalTot,g4_h,g4_theta,g4_kmean,g4_gwlinp,g4_pond,g4_dtold,g4_qtop,g4_qbot,g4_hbot,g4_itnumb,g4_fllowgwl,g4_k,g4_dimoca,g4_numbit,g4_fldecdt,g4_gwl,g6_q0,g6_flrunoff,g6_ftoph,g6_hsurf,g7_nraidt,g10_melt,g11_rfcp,g12_nrlevs,g12_qdra,g13_qssdi,g13_nird,g14_armpss,g14_frarmtrx,g14_qexcmpmtx,g14_dfdhmp,g14_ictopmp,g14_qmplatss,g14_idecmprat,g14_fldecmprat,g14_fldecMPmbf
  inquire(unit,size=extent);allocate(bytes(extent));rewind(unit);read(unit)bytes;close(unit)
 end function
end program
