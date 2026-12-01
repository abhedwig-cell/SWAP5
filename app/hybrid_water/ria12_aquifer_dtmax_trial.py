"""Explicit daily initial trial at configured DTMAX; every old guard stays literal."""
from dataclasses import replace
import hashlib
from pathlib import Path
import ria12_aquifer_terminal_water as original

POLICY = 'ria12-aquifer-complete-terminal-configured-dtmax-trial-v2'
ANCHOR = '         dt = max(dt, dsqrt(dtmin*dtmax))'
TRIAL = '         dt = dtmax  ! Explicit AQ29 configured-DTMAX daily initial trial'


def require_project(project):
    if project.water_polish_policy != POLICY:
        return None
    return original.require_project(replace(project, water_polish_policy=original.POLICY))


def apply_build(output, donor_build, project, patched):
    if require_project(project) is None:
        return patched
    proxy = replace(project, water_polish_policy=original.POLICY)
    patched = original.apply_build(output, donor_build, proxy, patched)
    path = Path(output) / 'timecontrol.f90'
    text = path.read_text(encoding='cp1252')
    assert text.count(ANCHOR) == 1 and TRIAL not in text
    # This chooses an initial trial only. Original get_dtevent(), nonlinear
    # iteration, rejected-trial rollback/reduction and8ULP clock floor remain.
    path.write_text(text.replace(ANCHOR, TRIAL, 1), encoding='cp1252')
    return patched


def metadata(project):
    if require_project(project) is None:
        return None
    result = original.metadata(replace(project, water_polish_policy=original.POLICY))
    return dict(result, policy=POLICY,
                original_complete_receipt_source_sha256=result['source_sha256'],
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                daily_initial_trial='Configured original DTMAX, then original event cap and strict rejection',
                original_daily_seed_anchor=ANCHOR, explicit_daily_trial=TRIAL,
                original_nonlinear_water_chemical_event_and_clock_criteria_unchanged=True)
