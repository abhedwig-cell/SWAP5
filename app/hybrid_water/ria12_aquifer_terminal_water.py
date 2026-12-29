"""Explicit complete original water receipt for bounded thermal RIA/aquifer."""
import hashlib
from pathlib import Path

POLICY = 'ria12-aquifer-complete-terminal-water-receipt-v1'
MODULE = 'hybrid_ria12_aquifer_terminal_water'


def require_project(project):
    if project.water_polish_policy != POLICY:
        return None
    from ria12_water_polish import thermal_aquifer_selection
    item = thermal_aquifer_selection(project.input_directory, project.original_output,
                                    project.time_step_policy, project.nodes)
    if project.macro or project.age or item is None:
        raise ValueError('Complete aquifer receipt requires bounded original thermal RIA12 aquifer')
    return item


def source():
    from weather_terminal_receipt import source as original, MODULE as previous
    text = original()
    assert previous in text and 'WEATHER_TERMINAL_WATER' in text
    return text.replace(previous, MODULE).replace('WEATHER_TERMINAL_WATER', 'RIA_AQUIFER_TERMINAL_WATER')


def metadata(project):
    if require_project(project) is None:
        return None
    from implicit_conductivity_retry import CLOCK_ULPS
    return dict(policy=POLICY, source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                generated_receipt_sha256=hashlib.sha256(source().encode('cp1252')).hexdigest(),
                water_limit_cm='1e-10', clock_ulp_floor=CLOCK_ULPS,
                ownership='Read-only original cumulative28-term trial receipt; original rollback owner',
                physical_equations_changed=False, inventories_or_fluxes_corrected=False,
                native_state_layout_changed=False, automatic_fallback=False)


def apply_build(output, donor_build, project, patched):
    if require_project(project) is None:
        return patched
    output = Path(output)
    (output / (MODULE + '.f90')).write_text(source(), encoding='cp1252')
    path = output / 'headcalc.f90'
    text = path.read_text(encoding='cp1252')
    anchor = '   use hybrid_step_budget, only: projected_water_residual'
    assert text.count(anchor) == 1
    text = text.replace(anchor, '   use ' + MODULE + ',only:terminal_water_residual\n' + anchor, 1)
    anchor = '         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
    assert text.count(anchor) == 1
    text = text.replace(anchor, anchor + '\n'
                        '         if(abs(terminal_water_residual())>1d-10*(t1900-budget_start+dt))flnonconv=.true.', 1)
    # Keep every exhausted Newton trial with its original rollback owner. Reuse
    # the admitted retry body, selecting this explicitly requested SWKIMPL0 route.
    from implicit_conductivity_retry import headcalc_source, time_source
    text = headcalc_source(text)
    assert text.count('swmacro==0.and.swkimpl==1') == 1
    path.write_text(text.replace('swmacro==0.and.swkimpl==1', 'swmacro==0.and.swkimpl==0'), encoding='cp1252')
    path = output / 'timecontrol.f90'
    text = (path if path.exists() else donor_build / 'swap-selected/timecontrol.f90').read_text(encoding='cp1252')
    text = time_source(text)
    assert text.count('swmacro==0.and.swkimpl==1') == 1
    path.write_text(text.replace('swmacro==0.and.swkimpl==1', 'swmacro==0.and.swkimpl==0'), encoding='cp1252')
    if 'timecontrol' not in patched:
        patched.append('timecontrol')
    return [MODULE, *patched]
