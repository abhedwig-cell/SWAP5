program test_salt_boundary_owner
  use, intrinsic :: iso_fortran_env, only: real64, int64
  use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
  use mod_fmr_salt_boundary_forcing_contract, only: FMR_C_DRAIN_UNIT_MG_CM3, fmr_c_drain_salt_forcing_t, &
       fmr_soil_salt_boundary_forcing_t, fmr_c_drain_salt_covers_interval, fmr_c_drain_salt_matches_trial, &
       fmr_soil_salt_boundary_matches_trial
  implicit none
  type(fmr_c_drain_salt_forcing_t)::drain,dcopy
  type(fmr_soil_salt_boundary_forcing_t)::soil,scopy
  real(real64)::nan,inf
  integer,parameter::unit=FMR_C_DRAIN_UNIT_MG_CM3
  integer(int64),parameter::id=12_int64
  nan=ieee_value(0._real64,ieee_quiet_nan);inf=ieee_value(0._real64,ieee_positive_inf)
  call check('drain-absent',fmr_c_drain_salt_covers_interval(drain,0._real64,1._real64),.false.)
  drain=fmr_c_drain_salt_forcing_t(.true.,0.25_real64,0._real64,2._real64,id,0_int64,unit)
  call check('drain-full-window',fmr_c_drain_salt_covers_interval(drain,0._real64,2._real64),.true.)
  call check('drain-contained-window',fmr_c_drain_salt_matches_trial(drain,id,0.5_real64,1.5_real64),.true.)
  call check('drain-wrong-source',fmr_c_drain_salt_matches_trial(drain,id+1,0._real64,1._real64),.false.)
  call check('drain-zero-handle',fmr_c_drain_salt_matches_trial(drain,0_int64,0._real64,1._real64),.false.)
  call check('drain-missing-start',fmr_c_drain_salt_covers_interval(drain,-1._real64,1._real64),.false.)
  call check('drain-missing-end',fmr_c_drain_salt_covers_interval(drain,0._real64,3._real64),.false.)
  call check('drain-zero-window',fmr_c_drain_salt_covers_interval(drain,1._real64,1._real64),.false.)
  call check('drain-nonfinite-time',fmr_c_drain_salt_covers_interval(drain,0._real64,inf),.false.)
  dcopy=drain;drain%unit_id=0
  call check('drain-unit',fmr_c_drain_salt_covers_interval(drain,0._real64,1._real64),.false.)
  drain=dcopy;drain%revision=-1
  call check('drain-negative-revision',fmr_c_drain_salt_covers_interval(drain,0._real64,1._real64),.false.)
  drain=dcopy;drain%concentration_mg_cm3=-0.1_real64
  call check('drain-negative-concentration',fmr_c_drain_salt_covers_interval(drain,0._real64,1._real64),.false.)
  drain=dcopy;drain%concentration_mg_cm3=0._real64
  call check('drain-true-zero',fmr_c_drain_salt_covers_interval(drain,0._real64,1._real64),.true.)
  drain=dcopy;drain%concentration_mg_cm3=nan
  call check('drain-nan',fmr_c_drain_salt_covers_interval(drain,0._real64,1._real64),.false.)
  call check('drain-copy-retained',fmr_c_drain_salt_matches_trial(dcopy,id,0._real64,1._real64),.true.)
  soil%available=.true.;soil%unit_id=unit;soil%source_id=id;soil%revision=4
  soil%valid_t0=0._real64;soil%valid_t1=2._real64;soil%matrix_top_mg_cm3=0.4_real64;soil%matrix_bottom_mg_cm3=0.2_real64
  call check('matrix-exclusive',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,2._real64),.true.)
  call check('matrix-source',fmr_soil_salt_boundary_matches_trial(soil,id+1,0._real64,1._real64),.false.)
  call check('matrix-absent-macro',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,1),.false.)
  scopy=soil;soil%matrix_bottom_mg_cm3=nan
  call check('matrix-nan',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64),.false.)
  soil=scopy;soil%matrix_top_mg_cm3=-1._real64
  call check('matrix-negative',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64),.false.)
  soil=scopy;soil%valid_t1=0.5_real64
  call check('matrix-expired',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64),.false.)
  soil=scopy;allocate(soil%macropore_top_mg_cm3(2));soil%macropore_top_mg_cm3=[0._real64,1._real64]
  call check('macro-missing-bottom',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,2),.false.)
  allocate(soil%macropore_bottom_mg_cm3(2));soil%macropore_bottom_mg_cm3=[2._real64,0._real64]
  call check('macro-two-domains',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,2),.true.)
  call check('macro-wrong-domain-count',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,1),.false.)
  call check('macro-zero-domain-count',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,0),.false.)
  call check('macro-matrix-route-rejects-array',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64),.false.)
  scopy=soil;soil%macropore_top_mg_cm3(1)=inf
  call check('macro-nonfinite',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,2),.false.)
  soil=scopy;soil%macropore_bottom_mg_cm3(2)=-1._real64
  call check('macro-negative',fmr_soil_salt_boundary_matches_trial(soil,id,0._real64,1._real64,2),.false.)
  call check('macro-array-copy-retained',fmr_soil_salt_boundary_matches_trial(scopy,id,0._real64,1._real64,2),.true.)
  write(*,'(a)')'SALT_BOUNDARY_STANDALONE_OWNER_PASS'
contains
  subroutine check(label,actual,expected)
    character(*),intent(in)::label
    logical,intent(in)::actual,expected
    if(actual.neqv.expected)then
      write(*,'(a)')'FAIL '//label
      stop 1
    end if
    write(*,'(a,1x,l1)')label,actual
  end subroutine
end program
