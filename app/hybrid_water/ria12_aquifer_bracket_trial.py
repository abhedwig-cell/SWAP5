"""One strict intermediate retry before the original factor-reduced endpoint."""
from dataclasses import replace
import hashlib
from pathlib import Path
import ria12_aquifer_terminal_water as original

POLICY = 'ria12-aquifer-complete-water-rejected-bracket-trial-v3'
MODULE = 'hybrid_aquifer_trial_bracket'


def require_project(project):
    if project.water_polish_policy != POLICY: return None
    return original.require_project(replace(project, water_polish_policy=original.POLICY))


def source():
    return '''module hybrid_aquifer_trial_bracket
  use ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  public::aq_mass_limited,aq_mark,aq_next_trial,aq_clear,aq_assert_inactive
  logical::aq_mass_limited=.false.
  integer::phase=0
  real(8)::original_lower=0d0
contains
  subroutine aq_mark(rejected,limit,stock)
    logical,intent(in)::rejected
    real(8),intent(in)::limit,stock
    if(.not.ieee_is_finite(limit).or..not.ieee_is_finite(stock).or.limit<=0d0.or.stock<0d0) &
      error stop 'Invalid aquifer bracket precision context'
    aq_mass_limited=rejected.and.limit<0.5d0*spacing(stock)
  end subroutine
  subroutine aq_next_trial(dt,factor)
    real(8),intent(inout)::dt
    real(8),intent(in)::factor
    real(8)::lower,upper
    if(.not.ieee_is_finite(dt).or..not.ieee_is_finite(factor).or.dt<=0d0.or.factor<=1d0) &
      error stop 'Invalid aquifer original reduction bracket'
    upper=dt
    if(phase==1)then
      if(original_lower<=0d0.or.original_lower>=upper)error stop 'Foreign aquifer pending bracket'
      dt=original_lower
      phase=0
      original_lower=0d0
    else
      lower=dt/factor
      if(aq_mass_limited)then
        dt=0.5d0*(upper+lower)
        if(dt<=lower.or.dt>=upper)error stop 'Unrepresentable aquifer intermediate trial'
        original_lower=lower
        phase=1
      else
        dt=lower
      end if
    end if
    aq_mass_limited=.false.
  end subroutine
  subroutine aq_clear()
    phase=0
    original_lower=0d0
    aq_mass_limited=.false.
  end subroutine
  subroutine aq_assert_inactive()
    if(phase/=0.or.original_lower/=0d0.or.aq_mass_limited) &
      error stop 'Active aquifer retry bracket cannot cross native boundary'
  end subroutine
end module
'''


def apply_build(output, donor_build, project, patched):
    if require_project(project) is None: return patched
    patched = original.apply_build(output, donor_build, replace(project, water_polish_policy=original.POLICY), patched)
    output = Path(output); (output / (MODULE + '.f90')).write_text(source(), encoding='cp1252')
    path = output / 'headcalc.f90'; text = path.read_text(encoding='cp1252')
    edits = [
        ('   use hybrid_step_budget, only: projected_water_residual',
         '   use ' + MODULE + ',only:aq_mass_limited,aq_mark\n   use variables,only:ivolbeg\n   use hybrid_step_budget, only: projected_water_residual'),
        ('   mass_polish_at = 0', '   mass_polish_at = 0\n   aq_mass_limited=.false.'),
        ('      flnonconv = .FALSE.', '      flnonconv = .FALSE.\n      aq_mass_limited=.false.'),
        ('         if(abs(terminal_water_residual())>1d-10*(t1900-budget_start+dt))flnonconv=.true.',
         '         if(abs(terminal_water_residual())>1d-10*(t1900-budget_start+dt))flnonconv=.true.\n'
         '         call aq_mark(flnonconv,1d-10*(t1900-budget_start+dt),ivolbeg)')]
    for before, after in edits:
        assert text.count(before) == 1, before
        text = text.replace(before, after, 1)
    path.write_text(text, encoding='cp1252')
    path = output / 'timecontrol.f90'; text = path.read_text(encoding='cp1252')
    edits = [('   use MOD_timer', '   use ' + MODULE + ',only:aq_next_trial,aq_clear\n   use MOD_timer'),
             ('\n   select case (task)', '\n   if(task==1.or.task==3)call aq_clear()\n   select case (task)'),
             ('            dt=dt/fact_dt_fldect', '            call aq_next_trial(dt,fact_dt_fldect)')]
    for before, after in edits:
        assert text.count(before) == 1, before
        text = text.replace(before, after, 1)
    path.write_text(text, encoding='cp1252')
    path = output / 'macropore.f90'; text = path.read_text(encoding='cp1252')
    before = '    subroutine hybrid_macro_checkpoint(restoring, clock, old_step, canopy_stock)'
    assert text.count(before) == 1
    text = text.replace(before, before + '\n      use ' + MODULE + ',only:aq_assert_inactive', 1)
    before = '      if (restoring) then'; assert text.count(before) == 1
    text = text.replace(before, '      call aq_assert_inactive()\n' + before, 1)
    path.write_text(text, encoding='cp1252')
    return [MODULE, *patched]


def metadata(project):
    if require_project(project) is None: return None
    result = original.metadata(replace(project, water_polish_policy=original.POLICY))
    return dict(result, policy=POLICY, original_complete_receipt_source_sha256=result['source_sha256'],
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                generated_bracket_sha256=hashlib.sha256(source().encode('cp1252')).hexdigest(),
                trigger='Last originally nonlinear-converged but mass-rejected trial, elapsed bound below half stock ULP',
                retry='One strict midpoint then exact original factor-reduced endpoint; no accepted state correction',
                transient_state='Reset at original TimeControl1/3; assert inactive at original native read/write boundary',
                original_nonlinear_water_chemical_event_and_clock_criteria_unchanged=True)
