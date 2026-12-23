module mod_fmr_parallel_pool_publication
  ! Shared publication implementation only. Pool admission and physical
  ! execution remain owned by their unchanged existing entry points.
  use, intrinsic :: iso_fortran_env, only: int64, real64
  use mod_transaction_reference, only: TX_MASS_MISSING_NONE, TX_MASS_MISSING_UNSPECIFIED
  use mod_canonical_contracts, only: canonical_mass_accounting_t
  use mod_fmr_runtime_core, only: fmr_logical_column_t, fmr_template_t, fmr_column_diagnostics_t, &
       fmr_aggregate_diagnostics_t, fmr_count_templates, fmr_build_execution_order
  use mod_fmr_serialized_multiswap_runtime, only: fmr_serialized_column_result_t, fmr_serialized_batch_diagnostics_t
  use mod_fmr_parallel_physical_scheduler, only: fmr_parallel_assignment_t
  implicit none
  private
  public :: initialize_parallel_outputs, build_parallel_aggregate, finalize_parallel_runtime
  public :: initialize_rejected_outputs, canonicalize_publication, find_template_index
contains
  subroutine initialize_parallel_outputs(columns, assignments, t0, t1, results, diagnostics, aggregate)
    type(fmr_logical_column_t), intent(in) :: columns(:)
    type(fmr_parallel_assignment_t), intent(in) :: assignments(:)
    real(real64), intent(in) :: t0, t1
    type(fmr_serialized_column_result_t), allocatable, intent(out) :: results(:)
    type(fmr_column_diagnostics_t), allocatable, intent(out) :: diagnostics(:)
    type(fmr_aggregate_diagnostics_t), intent(out) :: aggregate
    integer :: i, pos, idx

    allocate(results(size(columns)), diagnostics(size(columns)))
    aggregate = fmr_aggregate_diagnostics_t()
    do i = 1, size(columns)
      results(i)%column_id = columns(i)%column_id
      results(i)%requested_t0 = t0
      results(i)%requested_t1 = t1
      diagnostics(i)%column_id = columns(i)%column_id
      diagnostics(i)%template_id = columns(i)%template_id
      diagnostics(i)%backend = columns(i)%backend_id
      diagnostics(i)%execution_class = columns(i)%execution_class
      allocate(diagnostics(i)%worker_assignments(1))
      diagnostics(i)%worker_assignments = 0
    end do
    do pos = 1, size(assignments)
      idx = assignments(pos)%column_index
      results(idx)%dispatch_ordinal = pos
      diagnostics(idx)%worker_assignments(1) = assignments(pos)%worker_id
    end do
  end subroutine initialize_parallel_outputs

  subroutine build_parallel_aggregate(columns, diagnostics, assignments, batch_size, worker_count, aggregate)
    type(fmr_logical_column_t), intent(in) :: columns(:)
    type(fmr_column_diagnostics_t), intent(in) :: diagnostics(:)
    type(fmr_parallel_assignment_t), intent(in) :: assignments(:)
    integer, intent(in) :: batch_size, worker_count
    type(fmr_aggregate_diagnostics_t), intent(out) :: aggregate
    integer :: pos, idx, worker_id

    aggregate = fmr_aggregate_diagnostics_t()
    aggregate%columns = size(columns)
    aggregate%templates = fmr_count_templates(columns)
    aggregate%batches = (size(columns) + batch_size - 1) / batch_size
    aggregate%workers = worker_count
    allocate(aggregate%work_distribution(worker_count))
    aggregate%work_distribution = 0_int64

    do pos = 1, size(assignments)
      idx = assignments(pos)%column_index
      worker_id = assignments(pos)%worker_id
      aggregate%attempts = aggregate%attempts + diagnostics(idx)%attempts
      aggregate%retries = aggregate%retries + diagnostics(idx)%retries
      if (diagnostics(idx)%accepted == 0) aggregate%failures = aggregate%failures + 1
      if (diagnostics(idx)%accepted == 1) then
        aggregate%aggregate_unrounded_mass_residual = aggregate%aggregate_unrounded_mass_residual + &
             diagnostics(idx)%unrounded_mass_residual
      end if
      aggregate%work_distribution(worker_id) = aggregate%work_distribution(worker_id) + &
           int(diagnostics(idx)%attempts, int64)
    end do
  end subroutine build_parallel_aggregate

  subroutine finalize_parallel_runtime(results, assignments, worker_runtime, t0, t1, runtime)
    type(fmr_serialized_column_result_t), intent(in) :: results(:)
    type(fmr_parallel_assignment_t), intent(in) :: assignments(:)
    type(fmr_serialized_batch_diagnostics_t), intent(in) :: worker_runtime(:)
    real(real64), intent(in) :: t0, t1
    type(fmr_serialized_batch_diagnostics_t), intent(out) :: runtime
    integer :: pos, idx, w
    logical :: aggregate_complete

    runtime = fmr_serialized_batch_diagnostics_t()
    runtime%number_requested = size(results)
    runtime%effective_t0 = t0
    runtime%effective_t1 = t1
    runtime%deterministic_collection = .true.
    runtime%authoritative_aggregate_mass = canonical_mass_accounting_t()
    runtime%authoritative_aggregate_mass%interval_t0 = t0
    runtime%authoritative_aggregate_mass%interval_t1 = t1
    runtime%authoritative_aggregate_mass%missing_contribution_mask = TX_MASS_MISSING_UNSPECIFIED
    do w = 1, size(worker_runtime)
      runtime%max_simultaneous_real_physical_solves = max(runtime%max_simultaneous_real_physical_solves, &
           worker_runtime(w)%max_simultaneous_real_physical_solves)
    end do

    aggregate_complete = .true.
    do pos = 1, size(assignments)
      idx = assignments(pos)%column_index
      if (results(idx)%admitted) runtime%number_admitted = runtime%number_admitted + 1
      if (results(idx)%solver_executed) then
        runtime%number_executed = runtime%number_executed + 1
        runtime%physical_solve_count = runtime%physical_solve_count + 1
      end if
      if (results(idx)%committed) then
        runtime%number_committed = runtime%number_committed + 1
        aggregate_complete = aggregate_complete .and. results(idx)%mass%complete .and. &
             results(idx)%mass%missing_contribution_mask == TX_MASS_MISSING_NONE
        runtime%authoritative_aggregate_mass%accepted_transaction_count = &
             runtime%authoritative_aggregate_mass%accepted_transaction_count + &
             results(idx)%mass%accepted_transaction_count
        runtime%authoritative_aggregate_mass%storage_start = runtime%authoritative_aggregate_mass%storage_start + &
             results(idx)%mass%storage_start
        runtime%authoritative_aggregate_mass%storage_end = runtime%authoritative_aggregate_mass%storage_end + &
             results(idx)%mass%storage_end
        runtime%authoritative_aggregate_mass%storage_change = runtime%authoritative_aggregate_mass%storage_change + &
             results(idx)%mass%storage_change
        runtime%authoritative_aggregate_mass%total_in = runtime%authoritative_aggregate_mass%total_in + &
             results(idx)%mass%total_in
        runtime%authoritative_aggregate_mass%total_out = runtime%authoritative_aggregate_mass%total_out + &
             results(idx)%mass%total_out
        runtime%authoritative_aggregate_mass%residual = runtime%authoritative_aggregate_mass%residual + &
             results(idx)%mass%residual
        runtime%max_abs_column_mass_residual = max(runtime%max_abs_column_mass_residual, abs(results(idx)%mass%residual))
      else
        runtime%number_rejected = runtime%number_rejected + 1
      end if
    end do

    if (runtime%number_committed > 0 .and. aggregate_complete) then
      runtime%authoritative_aggregate_mass%complete = .true.
      runtime%authoritative_aggregate_mass%missing_contribution_mask = TX_MASS_MISSING_NONE
    else
      runtime%authoritative_aggregate_mass%complete = .false.
      runtime%authoritative_aggregate_mass%missing_contribution_mask = TX_MASS_MISSING_UNSPECIFIED
    end if
  end subroutine finalize_parallel_runtime

  subroutine initialize_rejected_outputs(columns, t0, t1, failure_classification, results, diagnostics, aggregate, runtime)
    type(fmr_logical_column_t), intent(in) :: columns(:)
    real(real64), intent(in) :: t0, t1
    character(len=*), intent(in) :: failure_classification
    type(fmr_serialized_column_result_t), allocatable, intent(out) :: results(:)
    type(fmr_column_diagnostics_t), allocatable, intent(out) :: diagnostics(:)
    type(fmr_aggregate_diagnostics_t), intent(out) :: aggregate
    type(fmr_serialized_batch_diagnostics_t), intent(out) :: runtime

    integer :: i

    allocate(results(size(columns)), diagnostics(size(columns)))
    aggregate = fmr_aggregate_diagnostics_t()
    runtime = fmr_serialized_batch_diagnostics_t()

    aggregate%columns = size(columns)
    aggregate%workers = 0
    aggregate%failures = size(columns)

    runtime%number_requested = size(columns)
    runtime%number_rejected = size(columns)
    runtime%effective_t0 = t0
    runtime%effective_t1 = t1
    runtime%authoritative_aggregate_mass%interval_t0 = t0
    runtime%authoritative_aggregate_mass%interval_t1 = t1
    runtime%authoritative_aggregate_mass%missing_contribution_mask = TX_MASS_MISSING_UNSPECIFIED

    do i = 1, size(columns)
      results(i)%column_id = columns(i)%column_id
      results(i)%requested_t0 = t0
      results(i)%requested_t1 = t1
      results(i)%admission_assessed = .true.
      results(i)%admitted = .false.
      results(i)%admission_status = failure_classification

      diagnostics(i)%column_id = columns(i)%column_id
      diagnostics(i)%template_id = columns(i)%template_id
      diagnostics(i)%backend = columns(i)%backend_id
      diagnostics(i)%execution_class = columns(i)%execution_class
      diagnostics(i)%rejected = 1
      diagnostics(i)%failure_classification = failure_classification
      allocate(diagnostics(i)%worker_assignments(0))
    end do
  end subroutine initialize_rejected_outputs

  subroutine canonicalize_publication(columns, results, diagnostics)
    type(fmr_logical_column_t), intent(in) :: columns(:)
    type(fmr_serialized_column_result_t), allocatable, intent(inout) :: results(:)
    type(fmr_column_diagnostics_t), allocatable, intent(inout) :: diagnostics(:)
    type(fmr_serialized_column_result_t), allocatable :: canonical_results(:)
    type(fmr_column_diagnostics_t), allocatable :: canonical_diagnostics(:)
    integer, allocatable :: order(:)
    integer :: pos, idx

    if (.not. allocated(results) .or. .not. allocated(diagnostics)) return
    if (size(results) /= size(columns) .or. size(diagnostics) /= size(columns)) return

    call fmr_build_execution_order(columns, order)
    allocate(canonical_results(size(results)), canonical_diagnostics(size(diagnostics)))
    do pos = 1, size(order)
      idx = order(pos)
      canonical_results(pos) = results(idx)
      canonical_diagnostics(pos) = diagnostics(idx)
    end do
    call move_alloc(canonical_results, results)
    call move_alloc(canonical_diagnostics, diagnostics)
  end subroutine canonicalize_publication

  integer function find_template_index(template_id, templates) result(index)
    integer(int64), intent(in) :: template_id
    type(fmr_template_t), intent(in) :: templates(:)
    integer :: i
    index = 0
    do i = 1, size(templates)
      if (templates(i)%template_id == template_id) then
        index = i
        return
      end if
    end do
  end function find_template_index
end module mod_fmr_parallel_pool_publication
