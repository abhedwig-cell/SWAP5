"""Explicit water-only Cauchy receipt and strict original-Newton pond policy."""
from pathlib import Path
import hashlib,json,math,re
import active_tillage48_pond_polish as pond
POLICY='tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3'

def require_project(project):
    if project.water_polish_policy!=POLICY:return None
    from active_tillage43 import SATURATED_POLICY,describe
    from experimental_project import inspect,one
    if (project.macro or project.solute or project.age or project.water_tolerance!=1e-10
            or project.tillage_reference!=SATURATED_POLICY
            or project.time_step_policy!='configured-dtmax-physical-growth-v2'):
        raise ValueError('Cauchy tillage polishing requires explicit reference48 water-only growth-v2 and unchanged1e-10 receipt')
    describe(project.input_directory,original_output=project.original_output)
    selected=inspect(project.input_directory);boundary=selected['boundary']
    if any(boundary.get(k)!=v for k,v in {'SWBOTB':3,'SWBOTB3IMPL':0,'SWBOTB3RESVERT':0,'SW3':2,'SW4':0}.items()):
        raise ValueError('Cauchy tillage polishing requires explicit original tabulated aquifer head, fixed resistance and no added flux')
    directory=Path(project.input_directory);text=(directory/'swap.swp').read_text(encoding='cp1252')
    def scalar(body,key):
        values=re.findall(r'(?mi)^[ \t]*'+key+r'[ \t]*=[ \t]*([^!\r\n]+)',body)
        if len(values)!=1 or len(values[0].split())!=1:raise ValueError('Missing/ambiguous Cauchy polishing parameter '+key)
        value=float(values[0].strip().replace('D','e').replace('d','e'))
        if not math.isfinite(value):raise ValueError('Nonfinite Cauchy polishing parameter '+key)
        return value
    if scalar(text,'RSROEXP')!=1.0 or scalar(text,'RSRO')<1e-3:
        raise ValueError('Cauchy polishing requires original linear pond runoff and resistance>=1e-3day')
    if selected['selectors']['SWBBCFILE']==0:
        bbc=text
    else:
        name=one(text,'BBCFIL',r"'[^']+'").strip("'")
        bbc=(directory/(name if name.lower().endswith('.bbc') else name+'.bbc')).read_text(encoding='cp1252')
    if scalar(bbc,'RIMLAY')<=0:raise ValueError('Cauchy polishing requires defined positive original resistance')
    return selected

def metadata(project):
    selected=require_project(project)
    if selected is None:return None
    return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                original_day_and_prefix_water_limits_cm='1e-10',additional_local_Newton_target_cm='1e-12',
                direct_nomacro_Cauchy_trial_receipt=True,inactive_macro_arrays_not_consumed=True,
                exact_existing_linear_pond_storage_Jacobian=True,
                original_budget_source_sha256=hashlib.sha256((Path(__file__).parent/'hybrid_step_budget.f90').read_bytes()).hexdigest(),
                exact_pond_template_source_sha256=hashlib.sha256(Path(pond.__file__).read_bytes()).hexdigest(),
                original_strict_guard_retained=True,physical_equations_changed=False,
                reported_stocks_or_fluxes_adjusted=False,automatic_fallback=False,
                bottom=3,drainage=selected['selectors']['SWDRA'])

def render_budget(before):
    old=b'(swbotb==3 .and. swsnow==1)'
    if before.count(old)!=1:raise ValueError('Foreign original no-macro trial receipt selector')
    after=before.replace(old,b'swbotb==3',1)
    assert after.replace(b'.or. swbotb==3)) then',b'.or. (swbotb==3 .and. swsnow==1))) then',1)==before
    return after

def budget_path(output,project,original):
    record=metadata(project)
    if record is None:return original
    original=Path(original)
    if original.resolve()!=(Path(__file__).parent/'hybrid_step_budget.f90').resolve():raise ValueError('Foreign Cauchy trial-budget owner')
    before=original.read_bytes();after=render_budget(before)
    path=Path(output)/'hybrid_step_budget.f90';path.write_bytes(after)
    (Path(output)/'TILLAGE48_CAUCHY_BUDGET_BUILD_V3.json').write_text(json.dumps(dict(record,before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=hashlib.sha256(after).hexdigest(),only_explicit_selected_Cauchy_source_copy_changed=True),indent=2)+'\n')
    return path

def apply_build(output,project,patched):
    record=metadata(project)
    if record is None:return patched
    path=Path(output)/'headcalc.f90';before=path.read_text(encoding='cp1252')
    if before.count(pond.ANCHOR)!=1 or pond.EXTRA in before or before.count(pond.TOP)!=1 or before.count(pond.IMPORT)!=1:
        raise ValueError('Foreign original Cauchy Newton trial or pond derivative')
    after=before.replace(pond.IMPORT,pond.IMPORT_AFTER,1).replace(pond.TOP,pond.POND,1).replace(pond.ANCHOR,pond.ANCHOR+'\n'+pond.EXTRA,1)
    assert after.replace(pond.ANCHOR+'\n'+pond.EXTRA,pond.ANCHOR,1).replace(pond.POND,pond.TOP,1).replace(pond.IMPORT_AFTER,pond.IMPORT,1)==before
    path.write_text(after,encoding='cp1252')
    (Path(output)/'TILLAGE48_CAUCHY_POLISH_BUILD_V3.json').write_text(json.dumps(dict(record,before_lf_sha256=hashlib.sha256(before.encode('cp1252')).hexdigest(),after_lf_sha256=hashlib.sha256(after.encode('cp1252')).hexdigest()),indent=2)+'\n')
    if 'headcalc' not in patched:patched.append('headcalc')
    return patched
