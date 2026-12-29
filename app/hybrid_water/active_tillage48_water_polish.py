"""Explicit extra Newton polishing for reference48 prescribed-flux receipts.

Keep the scientific day/prefix bounds, original equations and original strict
guard literal. No automatic fallback or adjustment of reported stocks/fluxes.
"""
from pathlib import Path
import hashlib,json
POLICY='tillage-strict-water-1e-12-polish48-v1'

def require_project(project):
    if project.water_polish_policy!=POLICY:return None
    from active_tillage43 import SATURATED_POLICY,describe
    from experimental_project import inspect
    if (project.macro or project.solute or project.tillage_reference!=SATURATED_POLICY
            or project.time_step_policy!='configured-dtmax-physical-growth-v2'):
        raise ValueError('Tillage polishing requires explicit water-only reference48 and physical growth v2')
    describe(project.input_directory,original_output=project.original_output)
    selected=inspect(project.input_directory)
    if selected['boundary']['SWBOTB'] not in (2,4,6,7):
        raise ValueError('Tillage polishing requires an existing explicit strict trial water receipt')
    return selected

def metadata(project):
    selected=require_project(project)
    if selected is None:return None
    return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                original_day_and_prefix_water_limits_cm='1e-10',additional_local_Newton_target_cm='1e-12',
                original_strict_guard_retained=True,physical_equations_changed=False,
                reported_stocks_or_fluxes_adjusted=False,automatic_fallback=False,
                bottom=selected['boundary']['SWBOTB'],drainage=selected['selectors']['SWDRA'])

def apply_build(output,project,patched):
    record=metadata(project)
    if record is None:return patched
    path=Path(output)/'headcalc.f90';before=path.read_text(encoding='cp1252')
    anchor='         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
    extra='         if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.'
    if before.count(anchor)!=1 or extra in before:raise ValueError('Foreign original tillage Newton water receipt')
    after=before.replace(anchor,anchor+'\n'+extra,1)
    assert after.replace(anchor+'\n'+extra,anchor,1)==before
    path.write_text(after,encoding='cp1252')
    (Path(output)/'TILLAGE48_WATER_POLISH_BUILD_V1.json').write_text(json.dumps(dict(record,before_lf_sha256=hashlib.sha256(before.encode('cp1252')).hexdigest(),after_lf_sha256=hashlib.sha256(after.encode('cp1252')).hexdigest()),indent=2)+'\n')
    if 'headcalc' not in patched:patched.append('headcalc')
    return patched
