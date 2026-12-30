! Component-only controlled hydraulic tables. No regional or timing claim.
program micro_lookup_memo_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_root_micro_matric_flux_table
 use mod_root_micro_de_willigen_process
 implicit none
 type(micro_de_willigen_parameters_t)::p
 type(micro_de_willigen_result_t)::reference,memo
 type(micro_lookup_diagnostics_t)::refstats,cachestats
 type(micro_matric_flux_table_t)::tables(2),unready,swap
 real(real64)::head(2),dz(2),density(2),stress(2),samples(MICRO_TABLE_POINTS),potential
 integer::i,status,total_hits
 logical::precise
 p%root_radius_cm=.0075d0;p%root_conductance_cm_per_day=3.5d-5
 p%stem_a0_per_day=3.1844d-5;p%stem_a1_per_cm=.00017768d0
 p%half_leaf_pressure_cm=16000;p%campbell_exponent=5
 p%pressure_tolerance_cm=1d-6;p%newton_tolerance_cm=1d-5
 p%residual_tolerance_cm_per_day=.0001d0;p%max_iterations=500;p%oxygen_mode=1;p%reduction_mode=1
 dz=10;density=[.5d0,.25d0];stress=1;potential=.3d0;head=[-100d0,-200d0]
 precise=.false.;total_hits=0
 do i=1,2
  samples=.01d0*i
  call build_micro_matric_flux_table(samples,samples(1),samples(1),tables(i),status)
  if(status/=MICRO_TABLE_OK)error stop 'native table construction'
 enddo
 call compare_case('normal')
 precise=.true.;call compare_case('precise');precise=.false.
 head(1)=nearest(-100d0,-1d0);call compare_case('head_one_ulp')
 head=[-100d0,-100d0];call compare_case('same_head_distinct_tables')
 swap=tables(1);tables(1)=tables(2);tables(2)=swap;call compare_case('changed_tables_new_invocation')
 head=[-100d0,-200d0];potential=1.3665230995636433d-11;stress=0
 call compare_case('actual_small_demand')
 if(sum(reference%potential_root_sink)<=0.or.reference%actual_uptake_total/=0)error stop 'source metadata/cutoff changed'
 potential=9.999d-11;stress=1;call compare_case('just_below_cutoff')
 potential=0;call compare_case('zero_demand')
 potential=.3d0;stress=0;call compare_case('zero_oxygen')
 stress=1d-12;call compare_case('nearzero_oxygen');stress=1
 head=[-20000d0,-50000d0];call compare_case('dry_cold_reference_negative')
 head=[-nearest(0d0,1d0),-100d0];call compare_case('subnormal_negative_head')
 head=[0d0,1d0];call compare_case('inactive_positive_heads')
 head=[-0d0,0d0];call compare_case('signed_zero_heads')
 head=[-1d200,-1d200];call compare_case('huge_head_Campbell')
 head=[-100d0,-200d0];p%max_iterations=1;call compare_case('native_iteration_refusal');p%max_iterations=500
 head(1)=ieee_value(0d0,ieee_quiet_nan);call compare_case('NaN_refusal')
 head=[-100d0,-200d0];density(1)=-1;call compare_case('invalid_density');density(1)=.5d0
 swap=tables(1);tables(1)=unready;call compare_case('unready_table_refusal');tables(1)=swap
 potential=nearest(0d0,1d0);call compare_case('subnormal_demand_metadata')
 ! MEMO_TOTAL_BEGIN
 if(total_hits<=0)error stop 'memo path never exercised'
 print '(a,i0)','TOTAL_EXACT_HITS ',total_hits
 ! MEMO_TOTAL_END
contains
 subroutine compare_case(label)
  character(*),intent(in)::label
  integer(int64)::words(8),other(8)
  call evaluate_micro_de_willigen(p,head,dz,density,stress,2,potential,tables,reference, &
   precise_pressure_search=precise,lookup_diagnostics=refstats)
  words=0
  words(1:4)=transfer([reference%actual_uptake_total,reference%root_pressure_cm, &
   reference%leaf_pressure_cm,reference%reduction_factor],words(1:4))
  if(allocated(reference%root_extraction_sink))words(5:6)=transfer(reference%root_extraction_sink,words(5:6))
  if(allocated(reference%potential_root_sink))words(7:8)=transfer(reference%potential_root_sink,words(7:8))
  ! MEMO_CONTROL_BEGIN
  call evaluate_micro_de_willigen(p,head,dz,density,stress,2,potential,tables,memo, &
   precise_pressure_search=precise,cache_matric_lookups=.true.,lookup_diagnostics=cachestats)
  if(reference%status/=memo%status)error stop 'native status changed'
  if(allocated(reference%root_extraction_sink).neqv.allocated(memo%root_extraction_sink))error stop 'sink allocation changed'
  if(allocated(reference%potential_root_sink).neqv.allocated(memo%potential_root_sink))error stop 'potential allocation changed'
  other=0
  other(1:4)=transfer([memo%actual_uptake_total,memo%root_pressure_cm,memo%leaf_pressure_cm,memo%reduction_factor],other(1:4))
  if(allocated(memo%root_extraction_sink))other(5:6)=transfer(memo%root_extraction_sink,other(5:6))
  if(allocated(memo%potential_root_sink))other(7:8)=transfer(memo%potential_root_sink,other(7:8))
  if(any(words/=other))error stop 'physical words changed'
  if(refstats%newton_exact_hits/=0)error stop 'default unexpectedly caches'
  if(refstats%newton_requests/=cachestats%newton_requests)error stop 'Newton path changed'
  if(cachestats%newton_requests/=cachestats%newton_native_evaluations+cachestats%newton_exact_hits)error stop 'lookup accounting'
  if(refstats%fresh_certificate_evaluations/=cachestats%fresh_certificate_evaluations)error stop 'fresh certificate count changed'
  if(reference%status==MICRO_DW_OK.and.reference%actual_uptake_total>0)then
   if(cachestats%fresh_certificate_evaluations<=0)error stop 'missing fresh final certificate'
  endif
  total_hits=total_hits+cachestats%newton_exact_hits
  print '(a,1x,a,5(1x,i0))','COUNTS',label,cachestats%setup_native_evaluations, &
   cachestats%newton_requests,cachestats%newton_native_evaluations,cachestats%newton_exact_hits, &
   cachestats%fresh_certificate_evaluations
  ! MEMO_CONTROL_END
  print '(a,1x,a,1x,i0,1x,8(z16.16,1x))','CASE',label,reference%status,words
 end subroutine
end program
