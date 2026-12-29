"""Explicit strict Newton target with the existing exact linear pond Jacobian."""
from pathlib import Path
import hashlib,json,re
POLICY='tillage-strict-water-1e-12-pond-jacobian48-v2'
ANCHOR='         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
EXTRA='         if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.'
TOP='   if (ftoph) dFdhM(1) = dFdhM(1) + kmean(1)/disnod(1)'
IMPORT='   use hybrid_step_budget, only: projected_water_residual'
IMPORT_AFTER=IMPORT+', linear_pond_top_jacobian\n   use variables, only: rsro, rsroexp, pondmx'
POND='''   if (ftoph) then
      if (flrunoff .and. rsroexp==1d0 .and. rsro>=1d-3) then
         dFdhM(1)=dFdhM(1)+linear_pond_top_jacobian(kmean(1)/disnod(1),dt,pond,pondmx,rsro)
      else
         dFdhM(1)=dFdhM(1)+kmean(1)/disnod(1)
      end if
   end if'''

def require_project(project):
    if project.water_polish_policy!=POLICY:return None
    from active_tillage43 import SATURATED_POLICY,describe
    from experimental_project import inspect
    if (project.macro or project.solute or project.tillage_reference!=SATURATED_POLICY
            or project.time_step_policy!='configured-dtmax-physical-growth-v2'):
        raise ValueError('Tillage pond polishing requires explicit water-only reference48 and physical growth v2')
    describe(project.input_directory,original_output=project.original_output)
    selected=inspect(project.input_directory)
    if selected['boundary']['SWBOTB'] not in (2,4,6,7):
        raise ValueError('Tillage pond polishing requires an existing explicit strict trial water receipt')
    text=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
    def scalar(key):
        values=re.findall(r'(?mi)^[ \t]*'+key+r'[ \t]*=[ \t]*([^!\r\n]+)',text)
        if len(values)!=1 or len(values[0].split())!=1:raise ValueError('Missing/ambiguous linear pond parameter '+key)
        return float(values[0].strip().replace('D','e').replace('d','e'))
    if scalar('RSROEXP')!=1.0 or scalar('RSRO')<1e-3:
        raise ValueError('Tillage pond polishing requires original linear runoff and resistance>=1e-3day')
    return selected

def metadata(project):
    selected=require_project(project)
    if selected is None:return None
    return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                original_day_and_prefix_water_limits_cm='1e-10',additional_local_Newton_target_cm='1e-12',
                exact_existing_linear_pond_storage_Jacobian=True,
                production_pond_Jacobian_source_sha256=hashlib.sha256((Path(__file__).parent/'hybrid_step_budget.f90').read_bytes()).hexdigest(),
                original_strict_guard_retained=True,physical_equations_changed=False,
                reported_stocks_or_fluxes_adjusted=False,automatic_fallback=False,
                bottom=selected['boundary']['SWBOTB'],drainage=selected['selectors']['SWDRA'])

def apply_build(output,project,patched):
    record=metadata(project)
    if record is None:return patched
    path=Path(output)/'headcalc.f90';before=path.read_text(encoding='cp1252')
    if before.count(ANCHOR)!=1 or EXTRA in before:raise ValueError('Foreign original tillage Newton receipt')
    already=TOP not in before
    if already:
        if before.count(POND)!=1 or before.count('only: projected_water_residual, linear_pond_top_jacobian')!=1:raise ValueError('Foreign existing original pond Jacobian')
        after=before
    else:
        if before.count(TOP)!=1 or before.count(IMPORT)!=1:raise ValueError('Foreign original pond Newton derivative')
        after=before.replace(IMPORT,IMPORT_AFTER,1).replace(TOP,POND,1)
        assert after.replace(POND,TOP,1).replace(IMPORT_AFTER,IMPORT,1)==before
    after=after.replace(ANCHOR,ANCHOR+'\n'+EXTRA,1)
    inverse=after.replace(ANCHOR+'\n'+EXTRA,ANCHOR,1)
    if not already:inverse=inverse.replace(POND,TOP,1).replace(IMPORT_AFTER,IMPORT,1)
    assert inverse==before
    path.write_text(after,encoding='cp1252')
    (Path(output)/'TILLAGE48_POND_POLISH_BUILD_V2.json').write_text(json.dumps(dict(record,existing_qualified_zero_flux_pond_Jacobian_preserved=already,before_lf_sha256=hashlib.sha256(before.encode('cp1252')).hexdigest(),after_lf_sha256=hashlib.sha256(after.encode('cp1252')).hexdigest()),indent=2)+'\n')
    if 'headcalc' not in patched:patched.append('headcalc')
    return patched
