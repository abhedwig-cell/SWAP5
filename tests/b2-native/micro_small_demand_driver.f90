! Component-only metadata/lineage test. Actual diagnosed demand and original
! grass scalars; manufactured hydraulic table and scalar checkpoint carrier.
module micro_small_demand_carrier
 use mod_transaction_reference,only:transaction_state_t
 implicit none
 type,extends(transaction_state_t)::scalar_t
 contains
  procedure::clone
 end type
contains
 subroutine clone(self,copy)
  class(scalar_t),intent(in)::self
  class(transaction_state_t),allocatable,intent(out)::copy
  allocate(copy,source=self)
 end subroutine
end module
program micro_small_demand_driver
 use iso_fortran_env,only:real64,int64
 use mod_root_micro_de_willigen_process
 use mod_root_micro_matric_flux_table
 use mod_kernel_transactions,only:kernel_committed_state_t,kernel_checkpoint_t
 use mod_fmr_wofost_accepted_window_lineage
 use micro_small_demand_carrier
 implicit none
 type(micro_de_willigen_parameters_t)::p
 type(micro_de_willigen_result_t)::r
 type(micro_matric_flux_table_t)::tables(2)
 type(kernel_committed_state_t)::physical
 type(kernel_checkpoint_t)::checkpoint
 type(fmr_wofost_trial_contribution_t)::trial
 class(transaction_state_t),allocatable::scalar
 real(real64)::head(2),dz(2),density(2),oxygen(2),samples(MICRO_TABLE_POINTS),potential,reduction(2),bad(2)
 integer::i,status,lineage_status,bad_status
 integer(int64)::words(8)
 logical::ok
 character(100)::arg
 call get_command_argument(1,arg);read(arg,*)potential
 call get_command_argument(2,arg);read(arg,*)oxygen(1);oxygen(2)=oxygen(1)
 p%root_radius_cm=.0075d0;p%root_conductance_cm_per_day=3.5d-5
 p%stem_a0_per_day=3.1844d-5;p%stem_a1_per_cm=.00017768d0
 p%half_leaf_pressure_cm=16000;p%campbell_exponent=5
 p%pressure_tolerance_cm=1d-6;p%newton_tolerance_cm=1d-5
 p%residual_tolerance_cm_per_day=.0001d0;p%max_iterations=500;p%oxygen_mode=1;p%reduction_mode=1
 head=[-100d0,-200d0];dz=[10d0,10d0];density=[.5d0,.25d0];samples=.01d0
 do i=1,2
  call build_micro_matric_flux_table(samples,samples(1),samples(1),tables(i),status)
  if(status/=MICRO_TABLE_OK)error stop 'table'
 enddo
 call evaluate_micro_de_willigen(p,head,dz,density,oxygen,2,potential,tables,r)
 if(r%status/=MICRO_DW_OK)error stop 'native micro'
 allocate(scalar_t::scalar)
 call physical%initialize(700_int64,scalar,ok,initial_time=46d0)
 if(.not.ok)error stop 'controlled scalar checkpoint'
 call physical%capture_checkpoint(checkpoint,ok);if(.not.ok)error stop 'checkpoint'
 call begin_wofost_trial_contribution(checkpoint,46d0+1d0/24,trial,status)
 if(status/=0)error stop 'trial'
 reduction=max(0d0,r%potential_root_sink-r%root_extraction_sink)
 call accumulate_wofost_trial_process_rate(trial,46d0,46d0+1d0/24,r%actual_uptake_total,potential,lineage_status, &
  deepest_root_oxygen_factor=oxygen(1),rootzone_drought_uptake_factor=1d0, &
  potential_root_sink=r%potential_root_sink,root_sink_reduction=reduction, &
  source_clipped_root_reduction=.true.,actual_root_sink=r%root_extraction_sink)
 words(1:2)=transfer(r%root_extraction_sink,[0_int64,0_int64])
 words(3)=transfer(r%actual_uptake_total,0_int64);words(4)=transfer(r%leaf_pressure_cm,0_int64)
 words(5:6)=transfer(r%potential_root_sink,[0_int64,0_int64])
 words(7)=transfer(r%root_pressure_cm,0_int64);words(8)=transfer(r%reduction_factor,0_int64)
 print '(a,8(z16.16,1x))','NATIVE_WORDS ',words
 print *, 'LINEAGE_STATUS',lineage_status
 print *, 'POTENTIAL_TOTAL',sum(r%potential_root_sink),'ACTUAL_TOTAL',r%actual_uptake_total
 ! The old omitted profile MUST still be refused by the unchanged lineage.
 if(potential>256*epsilon(1d0).and.potential<1d-10)then
  call begin_wofost_trial_contribution(checkpoint,46d0+1d0/24,trial,status)
  bad=0
  call accumulate_wofost_trial_process_rate(trial,46d0,46d0+1d0/24,0d0,potential,bad_status, &
   potential_root_sink=bad,root_sink_reduction=bad,source_clipped_root_reduction=.true.,actual_root_sink=bad)
  if(bad_status/=FMR_WOFOST_LINEAGE_INVALID_PROCESS_RATE)error stop 'omitted profile guard weakened'
  if(any(r%root_extraction_sink/=0).or.r%actual_uptake_total/=0)error stop 'source actual cutoff changed'
  print *, 'OMITTED_PROFILE_STILL_REFUSED',bad_status
 endif
end program
