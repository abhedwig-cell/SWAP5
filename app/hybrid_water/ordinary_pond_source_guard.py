"""Read-only complete HeadCalc identity for the qualified ordinary source forms.

These are actual B96 numeric compiler postimages, shared across O0/O2. The
project and existing native/output metadata independently select the form.
No field in the caller's mutable donor-generated hash inventory authorizes it.
"""
import hashlib
from pathlib import Path

HEADS = {
    'groundwater': 'a13d2e813001ff1d366cca902c8384a4347e00627a4996fb5ed5f7a612fde4f9',
    'cde': '8564da21cbc664908d9f0faa78e2a32da3422e72b16d9d23a1cda8ef12a97d08',
    'cde-step': '0d5c03b9de4748cdff7b734ead3d4b2147e65464410cdd9f9e22ffda1097249a',
    'water-step': 'f20a1f5e12c3d206d962f49491398b160328bc992fe60594750812b8a40898c3',
    'water': '1ba937ea6db926f0a91d985c9e9db386ae8322e3ed253b81ff6bf82566c73150',
}


def validate(bundle, project, identity):
    if not identity.get('ordinary_implicit_pond_switch'):
        return
    from experimental_project import inspect
    report = inspect(project.input_directory)
    if report['boundary']['SWBOTB'] == 1:
        if identity['original_output'].get('groundwater_cde_clock'):
            from groundwater_cde_clock_source_guard import validate as validate_groundwater_clock
            return validate_groundwater_clock(bundle,identity)
        form = 'groundwater'
    else:
        step = identity['original_output'].get('flprintdt')
        if type(step) is not bool:
            raise ValueError('Foreign ordinary implicit original output source form')
        form = ('cde' if project.solute else 'water')+('-step' if step else '')
    from coefficient56_chemical import enabled as coefficient_cde_enabled
    if project.solute and (identity['original_output'].get('native_codec') == 'S5IOC001' or coefficient_cde_enabled(project) and report['boundary']['SWBOTB']==6):
        # The original dense daily CDE route adds private solute output state,
        # but its HeadCalc has the ordinary water trial body, not a subdaily
        # CDE output-clock trial. Bind that choice to actual original inputs.
        from original_output import selection as dense_original_selection
        dense=dense_original_selection(project)
        if (dense['nprintday'] != 1 or dense['flprintdt'] or
                dense['requested_period'] != 1):
            raise ValueError('Foreign actual ordinary dense CDE source form')
        form='water'
    if project.solute:
        # Ordinary interval output carries private CDE state without adding
        # the distinct subdaily hydraulic trial. Select the existing complete
        # water-trial parent from actual inputs, never a mutable source hash.
        from cde_interval_output import active_selection as interval_selection
        from cde_clock_output import active_selection as clock_selection
        interval=interval_selection(project)
        if interval is not None and clock_selection(project) is None and report['boundary']['SWBOTB']!=1:
            if identity['original_output'].get('cde_interval_output') is not True:
                raise ValueError('Foreign actual ordinary CDE interval source form')
            form='water'
    # NoHeat daily RIA CDE carries private output state with the water trial.
    from implicit_ria12_noheat_state import selected as noheat_ria12_selected
    from ria12_active_state import selected as active_ria_selected
    active_ria=active_ria_selected(project)
    if project.solute and (noheat_ria12_selected(project) is not None or
                          active_ria is not None and not active_ria['heat']):
        form='water'
    source = (Path(bundle)/'headcalc.f90').read_bytes().replace(b'\r\n', b'\n')
    from coefficient59_cde_water_clock import head_parent as monthly_cde_clock_parent
    source=monthly_cde_clock_parent(source.decode('cp1252'),project).encode('cp1252')
    from coefficient58_water_clock import head_parent as calendar_clock_parent
    source=calendar_clock_parent(source.decode('cp1252'),project).encode('cp1252')
    from coefficient55_water_polish import head_parent as coefficient_head_parent
    source=coefficient_head_parent(source.decode('cp1252'),project).encode('cp1252')
    from coefficient55_affine_polish import head_parent as coefficient_affine_head_parent
    source=coefficient_affine_head_parent(source.decode('cp1252'),project).encode('cp1252')
    if b'ria12_mean_chain' in source:
        from ria12_active_mean_limits import selected as mean_limits_selected,inverse_headcalc
        if mean_limits_selected(project) is None:
            raise ValueError('Foreign active RIA zero-conductivity Jacobian')
        source=inverse_headcalc(source.decode('cp1252')).encode('cp1252')
    from implicit_closed_desaturation import restore as restore_desaturation
    source=restore_desaturation(source.decode('cp1252')).encode('cp1252')
    from ria12_event_closure import head_parent as ria12_event_head_parent
    source=ria12_event_head_parent(source,project)
    from ria12_water_polish import POLICY as RIA_PRECISION,require_project as ria_precision_project
    if project.water_polish_policy==RIA_PRECISION:
        selected_precision=ria_precision_project(project)
        if selected_precision.get('implicit')==1:
            original=b'         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
            extra=b'\n         if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.'
            if source.count(original+extra)!=1:raise ValueError('Foreign explicitly requested implicit NoHeat polishing guard')
            source=source.replace(original+extra,original,1)
            # The existing declared growth-v2 instrumentation is source-bound
            # at its actual import, initialization and physical iteration sites.
            blocks=[
                (b'   use hybrid_day_window, only: budget_enabled, budget_step, budget_total, budget_start, budget_retries\n',
                 b'   use MOD_timer, only: hybrid_physical_iterations\n',b''),
                (b'   mass_polish_at = 0\n',b'   hybrid_physical_iterations=0\n',b''),
                (b'      sumold = sump\n\n',
                 b'      if (flnonconv) hybrid_physical_iterations=0\n      if (.not.flnonconv.and.hybrid_physical_iterations==0) hybrid_physical_iterations=numbit\n',
                 b'      if (budget_enabled .and. .not.flnonconv) then\n')]
            for before,addition,after in blocks:
                actual=before+addition+after
                if source.count(actual)!=1:raise ValueError('Foreign positioned NoHeat physical-iteration provider')
                source=source.replace(actual,before+after,1)
    if not project.solute:
        from perstep_output_domain import active_selection as perstep_selection
        perstep=perstep_selection(project)
        if perstep is not None and not perstep['swsnow']:
            if identity['original_output'].get('perstep_domain') is not True:
                raise ValueError('Foreign actual ordinary per-step source form')
            from initial_profile_calendar import perstep_water_parent_inverse
            source=perstep_water_parent_inverse(source.decode('cp1252')).encode('cp1252')
            form='water'
    if report['boundary']['SWBOTB'] == 5:
        # Invert only the literal admitted prescribed-head receipt projection.
        # The whole numerical body must still equal the qualified air-boundary
        # parent below; no generated/candidate hash authorizes a provider.
        from groundwater_snow_retry import inverse
        from lower_boundary_receipt import render_headcalc
        template=('logical                          :: flboth, flok\n'
                  '         budget_step=projected_water_residual()\n'
                  '            budget_step = projected_water_residual()\n')
        source=render_headcalc(inverse(source.decode('cp1252'),
            lambda text:render_headcalc(text,5),template),8).encode('cp1252')
    if project.solute and form=='cde-step':
        # The retained B96 cde-step hash is the actual bottom5 receipt form,
        # not another soil/clock equation. Above, that literal boundary receipt
        # has been inverted to bottom8. Compare the COMPLETE canonical body
        # with the retained B96 cde parent (including all clock trial terms).
        from cde_clock_output import active_selection as clock_selection
        clock=clock_selection(project)
        if clock is not None and clock['flprintdt']:
            form='cde'
    if report['boundary']['SWBOTB']==6:
        from closed_zero_boundary import input_domain as closed_domain
        from implicit_tabular_conductivity import enabled as tabular_implicit_enabled
        from implicit_ria12_state import selected as ria12_implicit_selected
        from external_coefficients55 import enabled as coefficient_enabled
        text=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
        if closed_domain(text,report['selectors'],project.original_output) or tabular_implicit_enabled(project) or ria12_implicit_selected(project) is not None or coefficient_enabled(project):
            # The newly composed ordinary closed6 dense domains all retain
            # the exact qualified water HeadCalc. Reconstruct only the known
            # independent bottom8 receipt before comparing the WHOLE body.
            from lower_boundary_receipt import render_headcalc
            source=render_headcalc(source.decode('cp1252'),8).encode('cp1252')
            form='water'
            from closed_default_calendar import selection as default_selection,trial_head_parent_inverse
            default=default_selection(project)
            if default is not None and default['clock'] and not project.solute:
                source=trial_head_parent_inverse(source.decode('cp1252')).encode('cp1252')
            from cde_clock_output import active_selection as actual_clock_selection
            clock=actual_clock_selection(project) if project.solute else None
            if clock is not None and (clock.get('closed_implicit_calendar') or clock.get('closed_default_calendar')):
                # Invert only the literal original zero-bottom trial receipt;
                # the entire remaining HeadCalc must equal its qualified parent.
                from analytical_cde_calendar import HEAD_GUARD,head_guard
                actual=head_guard(6).encode('cp1252')
                if source.count(actual)!=1:raise ValueError('Foreign complete closed implicit CDE clock trial receipt')
                source=source.replace(actual,HEAD_GUARD.encode('cp1252'),1)
                form='cde'
    if hashlib.sha256(source).hexdigest() != HEADS[form]:
        raise ValueError('Foreign actual ordinary implicit coupled HeadCalc provider')
