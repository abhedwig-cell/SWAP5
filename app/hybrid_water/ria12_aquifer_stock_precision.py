"""Explicit atomic-day stock-formation precision experiment on original V3.

The original physical state,28 exported terms, nonlinear thresholds, elapsed
water limit, rollback and retry choices stay literal. Derived day-start arrays
exist only within one atomic day and must be cleared before native read/write.
"""
from dataclasses import replace
from pathlib import Path
import hashlib
import ria12_aquifer_bracket_trial as original
import aquifer_stock_precision_reference as reference
POLICY='ria12-aquifer-original-array-stock-projection-precision-v1'
MODULE='hybrid_aquifer_precise_stock_day'

def require_project(project):
    if project.water_polish_policy!=POLICY:return None
    return original.require_project(replace(project,water_polish_policy=original.POLICY))

def source():
    return """module hybrid_aquifer_precise_stock_day
  use hybrid_aquifer_stock_precision_reference,only:precise_stock_residual
  implicit none
  private
  public::precise_begin_day,precise_end_day,precise_day_residual,precise_assert_inactive
  real(8),allocatable::initial_theta(:),initial_dz(:)
  real(8)::day_clock=0d0
  logical::ready=.false.
contains
  subroutine precise_assert_inactive()
    if(ready.or.allocated(initial_theta).or.allocated(initial_dz)) &
      error stop 'Active stock projection cannot cross native boundary'
  end subroutine
  subroutine precise_begin_day()
    use MOD_grid,only:numnod,dz
    use variables,only:theta,t1900
    call precise_assert_inactive()
    if(numnod<1)error stop 'Invalid precision day grid'
    allocate(initial_theta(numnod),initial_dz(numnod))
    initial_theta=theta(1:numnod)
    initial_dz=dz(1:numnod)
    day_clock=t1900
    ready=.true.
  end subroutine
  function precise_day_residual(terms) result(value)
    use MOD_grid,only:numnod,dz
    use variables,only:theta,t1900
    real(8),intent(in)::terms(28)
    real(8)::value
    if(.not.ready)error stop 'Missing original day-start projection'
    if(t1900<day_clock.or.t1900>day_clock+1d0.or.size(initial_theta)/=numnod) &
      error stop 'Foreign stock projection context'
    if(any(initial_dz/=dz(1:numnod)))error stop 'Changed stock projection grid'
    value=real(precise_stock_residual(terms,initial_theta,theta(1:numnod),initial_dz),8)
  end function
  subroutine precise_end_day()
    if(.not.ready)error stop 'Missing active stock projection day'
    deallocate(initial_theta,initial_dz)
    ready=.false.
    day_clock=0d0
    call precise_assert_inactive()
  end subroutine
end module
"""

def apply_build(output,donor_build,project,patched):
    if require_project(project) is None:return patched
    patched=original.apply_build(output,donor_build,replace(project,water_polish_policy=original.POLICY),patched)
    output=Path(output)
    (output/(reference.MODULE+'.f90')).write_text(reference.source(),encoding='cp1252')
    (output/(MODULE+'.f90')).write_text(source(),encoding='cp1252')
    path=output/'hybrid_ria12_aquifer_terminal_water.f90';text=path.read_text(encoding='cp1252')
    old='    use variables,only:tcum,dt';assert text.count(old)==1
    text=text.replace(old,'    use '+MODULE+',only:precise_day_residual\n'+old)
    old='    residual=real(sum(real(terms,real128)),8)';assert text.count(old)==1
    text=text.replace(old,'    residual=precise_day_residual(terms)')
    old="'RIA_AQUIFER_TERMINAL_WATER',residual,terms";assert text.count(old)==1
    text=text.replace(old,"'RIA_AQUIFER_TERMINAL_WATER',real(sum(real(terms,real128)),8),terms")
    old='  end function';assert text.count(old)==1
    text=text.replace(old,"    if(tcum+dt>=1d0-1d-8)write(*,'(a,1x,es25.17e3)') 'RIA_AQUIFER_PRECISION40_TERMINAL',residual\n"+old)
    path.write_text(text,encoding='cp1252')
    path=output/'swap_main.f90';text=path.read_text(encoding='cp1252')
    old='use iso_fortran_env, only: output_unit';assert text.count(old)==1
    text=text.replace(old,'use '+MODULE+',only:precise_begin_day\n'+old)
    old='      budget_start = t1900';assert text.count(old)==1
    text=text.replace(old,old+'\n      call precise_begin_day()')
    path.write_text(text,encoding='cp1252')
    path=output/'swap.f90';text=path.read_text(encoding='cp1252')
    old='use MOD_macropore,       only: macrostatevar, macropore, hybrid_macro_checkpoint';assert text.count(old)==1
    text=text.replace(old,'use '+MODULE+',only:precise_end_day\n'+old)
    old='      if (flDayEnd .and. t1900 == checkpoint_clock) then';assert text.count(old)==1
    text=text.replace(old,'      if(flDayEnd)call precise_end_day()\n'+old);path.write_text(text,encoding='cp1252')
    path=output/'macropore.f90';text=path.read_text(encoding='cp1252')
    old='      use hybrid_aquifer_trial_bracket,only:aq_assert_inactive';assert text.count(old)==1
    text=text.replace(old,old+'\n      use '+MODULE+',only:precise_assert_inactive')
    old='      call aq_assert_inactive()';assert text.count(old)==1
    text=text.replace(old,old+'\n      call precise_assert_inactive()');path.write_text(text,encoding='cp1252')
    return [reference.MODULE,MODULE,*patched]

def metadata(project):
    if require_project(project) is None:return None
    result=original.metadata(replace(project,water_polish_policy=original.POLICY))
    return dict(result,policy=POLICY,original_V3_policy=original.POLICY,
      precision_controller_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      precision_source_sha256=hashlib.sha256(source().encode('cp1252')).hexdigest(),
      projection_source_sha256=hashlib.sha256(reference.source().encode('cp1252')).hexdigest(),
      original28_exported_terms_and_ledger_remain_literal=True,water_and_nonlinear_limits_changed=False,
      physical_inventory_or_flux_written=False,initial_stock='Exact products of genuine atomic-day starting theta and unchanged dz, real128 sum',
      lifetime='Begin every atomic day; clear before native boundary; refuse missing/foreign/grid-changed contexts',
      old_source_BUILD_or_native_binding_reused=False,full_host_qualified=False)
