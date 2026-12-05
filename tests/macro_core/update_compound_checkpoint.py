"""Update compact recovery pointers after the selected compound qualification."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
LEGACY=Path('C:/Users/Veldh012/swap5-macro-complete01/integration/macro-complete01')
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def main():
    integration=ROOT/'integration/macro-core-priority04'
    receipt=read(LEGACY/'PRIORITY04_COMPOUND_RECEIPT.json')
    record=dict(receipt='integration/macro-complete01/PRIORITY04_COMPOUND_RECEIPT.json',archive_sha256=receipt['archive']['sha256'],
      qualified='O0/O2each25routes; all compound native bytes exact; genuine rejection/rollback/direct retry and own accepted cold restart exact.',
      standard_preservation='O0/O2each18routes; all prior version2 standard and macro-off native bytes unchanged.',
      maximum_native_seconds=receipt['maximum_native_seconds'],
      limitation=receipt['canopy_inventory_scope'])
    p=integration/'STATUS.json';d=read(p)
    d['status']='ORIGINAL_INITIAL_COMPOUND_RUNTIME_AND_NATIVE_QUALIFIED_INTEGRAL_TRAJECTORY_OPEN'
    d['original_andelst_compound']=record;d['next_action']=receipt['next_batch']
    paths=subprocess.check_output(['git','diff','--name-only',d['baseline'],'--','src'],cwd=ROOT,text=True).splitlines()
    d['production_delta']=paths
    change='Native version3 preserves existing Rutter/Boesten/macro owner; exact hydraulic-view subtype and water-only composition admitted without heat. Versions1/2 preserved.'
    if change not in d['interfaces_changed']:d['interfaces_changed'].append(change)
    surface=LEGACY/'PRIORITY04_SURFACE_RUNTIME_RECEIPT.json'
    if surface.exists():
        s=read(surface);d['status']='ATOMIC_SURFACE_MACRO_INTERFACE_QUALIFIED_ORIGINAL_CROP_DRAINAGE_AND_PERIOD_OPEN'
        d['surface_atomic_runtime']=dict(receipt='integration/macro-complete01/'+surface.name,archive_sha256=s['archive']['sha256'],
          O0_O2_cases=s['cases'],routes_per_case_per_variant=25,maximum_native_seconds=s['maximum_native_seconds'],
          independent_total_residual_cm=s['maximum_independent_total_residual_cm'],
          original_dry_and_standard_native_preserved=True,historical_application=False)
        d['next_action']=s['next_batch']
    window=LEGACY/'PRIORITY04_WINDOW_BUDGET_RECEIPT.json'
    if window.exists():
        w=read(window);d['status']='ATOMIC_SURFACE_AND_FIRST_DRY_WINDOW_QUALIFIED_FULL_APPLICATION_OPEN'
        d['first_dry_window']=dict(receipt='integration/macro-complete01/'+window.name,archive_sha256=w['archive']['sha256'],
          duration_days=w['end_days'],original_DTMAX_days=w['original_DTMAX_days'],outer_intervals=435,
          O0_O2_native_bytes_exact=True,initial_cold_exact=True,statistics=w['statistics'],
          limitation=w['scope'],numerical_policy_scope=w['implementation_scope'])
        d['next_action']=w['next_batch']
    drainage=LEGACY/'PRIORITY04_DRAINAGE_GWL_RECEIPT.json'
    rollback=LEGACY/'PRIORITY04_RAIN_ROLLBACK_RECEIPT.json'
    if drainage.exists():
        g=read(drainage);d['status']='RAIN_DRAINAGE_AND_PROFILE_GROUNDWATER_INTERFACE_QUALIFIED_FULL_APPLICATION_OPEN'
        d['drainage_groundwater']=dict(receipt='integration/macro-complete01/'+drainage.name,archive_sha256=g['archive']['sha256'],
          end_days=g['end_days'],own_accepted_cold_and_O0_O2_native_exact=True,
          maximum_profile_residual_cm=g['maximum_zero_pressure_surface_residual_cm'],
          maximum_inventory_residual_cm=g['maximum_independent_rain_inventory_residual_cm'],
          maximum_native_seconds=g['maximum_native_seconds'],normal_drainage_activity=g['normal_drainage_activity'])
        d['qualification']['coherent_closure_sources']=181;d['qualification']['portable_feature_gate_count']=19
        for key in ('original_andelst_initial','original_andelst_root','original_andelst_compound','surface_atomic_runtime','first_dry_window'):
            if key in d:d[key]['groundwater_disposition']=g['supersession']
        d['next_action']=g['next_batch']
    if rollback.exists():
        r=read(rollback);d['post_solve_rain_rollback']=dict(receipt='integration/macro-complete01/'+rollback.name,
          archive_sha256=r['archive']['sha256'],complete_native_owner_unchanged=True,direct_smaller_and_cold_exact=True,
          diagnostic_refusal=r['diagnostic_rejection'],maximum_native_seconds=r['maximum_native_seconds'])
    day=LEGACY/'PRIORITY04_DAY_BOUNDARY_RECEIPT.json'
    if day.exists():
        b=read(day);d['status']='FIRST_ORIGINAL_WATER_ONLY_DAY_AND_FIXED_CROP_BOUNDARY_QUALIFIED_FULL_APPLICATION_OPEN'
        d['scope']=b['scope'];d['next_action']=b['next_batch']
        d['first_daily_crop_boundary']=dict(receipt='integration/macro-complete01/'+day.name,archive_sha256=b['archive']['sha256'],
          end_days=b['end_days'],statistics=b['statistics'],native=b['native'],limitations=b['limitations'])
    bootstrap=LEGACY/'PRIORITY04_BOOTSTRAP_RECEIPT.json'
    if bootstrap.exists():
        app=read(bootstrap);d['status']='STANDARD_MACRO_PRODUCTION_BOOTSTRAP_AND_FIRST_ORIGINAL_WATER_ONLY_DAY_QUALIFIED_NATIVE_IMPORT_OPEN'
        d['next_action']=app['next_batch']
        d['production_bootstrap']=dict(receipt='integration/macro-complete01/'+bootstrap.name,archive_sha256=app['archive']['sha256'],
          scope=app['scope'],profile=app['profile'],numerical_policy=app['numerical_policy'],
          original_first_day=app['original_first_day'],macro_off=app['macro_off'],remaining=app['remaining'])
    native=LEGACY/'PRIORITY04_BOOTSTRAP_NATIVE_RECEIPT.json'
    if native.exists():
        own=read(native);d['status']='STANDARD_MACRO_PRODUCTION_BOOTSTRAP_AND_OWN_DAILY_NATIVE_CONTINUATION_QUALIFIED_FULL_APPLICATION_OPEN'
        d['next_action']=own['next_batch']
        d['production_bootstrap_native']=dict(receipt='integration/macro-complete01/'+native.name,archive_sha256=own['archive']['sha256'],
          origin=own['origin'],end=own['end'],statistics=own['statistics'],limitations=own['limitations'])
        if 'production_bootstrap' in d:d['production_bootstrap']['remaining']=own['limitations']
    following=LEGACY/'PRIORITY04_NEXT_DAY_RECEIPT.json'
    if following.exists():
        wet=read(following);d['status']='NEXT_ORIGINAL_WATER_DAY_NATIVE_AND_ACTIVE_ORDINARY_DRAINAGE_QUALIFIED_FULL_APPLICATION_OPEN'
        d['scope']=wet['scope'];d['next_action']=wet['next_batch']
        d['next_original_water_day']=dict(receipt='integration/macro-complete01/'+following.name,archive_sha256=wet['archive']['sha256'],
          statistics=wet['statistics'],native_inventories=wet['native_inventories'])
        d['qualification']['scope']='Original two-cell standard-core verification; original-input application criteria are separately recorded in named receipts, not a1e-12application claim.'
    capacity=LEGACY/'PRIORITY04_CAPACITY_THERMAL_RECEIPT.json'
    if capacity.exists():
        c=read(capacity);d['capacity_thermal_assessment']=dict(receipt='integration/macro-complete01/'+capacity.name,
          archive_sha256=c['archive']['sha256'],capacity=c['capacity_statistics'],thermal=c['thermal_component'],
          production_source_change=False,limitations=c['thermal_scope'])
        d['next_action']=c['next_batch']
    prescribed=LEGACY/'PRIORITY04_PRESCRIBED_CALENDAR_RECEIPT.json'
    if prescribed.exists():
        q=read(prescribed);d['prescribed_fixed_calendar']=dict(receipt='integration/macro-complete01/'+prescribed.name,
          archive_sha256=q['archive']['sha256'],scope=q['scope'],open=q['open'])
        d['next_action']=q['next_batch']
    refusal=LEGACY/'PRIORITY04_FIRST_TRAJECTORY_REFUSAL_RECEIPT.json'
    if refusal.exists():
        z=read(refusal);d['status']='PRESCRIBED_CALENDAR_INTEGRATED_FIRST_ORIGINAL_TRAJECTORY_REFUSAL_AT_DAY2_044'
        d['first_original_trajectory_refusal']=dict(receipt='integration/macro-complete01/'+refusal.name,
          archive_sha256=z['archive']['sha256'],actual_end_days=z['actual_end_days'],refusal=z['refusal'],hydraulic_finding=z['hydraulic_finding'])
        d['next_action']=z['next_batch']
    matrix=LEGACY/'PRIORITY04_MATRIX_ORIGIN_RECEIPT.json'
    lifecycle=LEGACY/'PRIORITY04_MATRIX_LIFECYCLE_RECEIPT.json'
    if matrix.exists():
        m=read(matrix);d['matrix_origin_conductivity']=dict(receipt='integration/macro-complete01/'+matrix.name,
          archive_sha256=m['archive']['sha256'],scope=m['scope'],statistics=m['statistics'])
        d['status']='MATRIX_ORIGIN_K_BINDING_SAME_PHYSICAL_CONTEXT_CONVERGES_STANDARD_PRESERVED_FULL_APPLICATION_OPEN'
        d['next_action']=m['next_batch']
    if lifecycle.exists():
        lc=read(lifecycle);d['matrix_origin_lifecycle']=dict(receipt='integration/macro-complete01/'+lifecycle.name,
          archive_sha256=lc['archive']['sha256'],scope=lc['scope'],statistics=lc['statistics'])
        d['next_action']=lc['next_batch']
    current=LEGACY/'PRIORITY04_CURRENT_PREFIX_RECEIPT.json'
    if current.exists():
        cp=read(current);d['current_matrix_origin_prefix']=dict(receipt='integration/macro-complete01/'+current.name,
          archive_sha256=cp['archive']['sha256'],scope=cp['scope'],statistics=cp['statistics'],later_refusal=cp['later_refusal'])
        d['status']='CURRENT_K_PROFILE_ORIGINAL_INITIAL_PREFIX_AND_OWN_RESTARTS_QUALIFIED_ENTRY_LAW_FAILURE_REMAINS'
        d['next_action']=cp['next_batch']
    manual=LEGACY/'PRIORITY04_MANUAL_DARCY_RECEIPT.json'
    if manual.exists():
        md=read(manual);d['manual_darcy_variant']=dict(receipt='integration/macro-complete01/'+manual.name,
          archive_sha256=md['archive']['sha256'],scope=md['scope'],statistics=md['statistics'])
        d['status']='SEPARATE_MANUAL_DARCY_VARIANT_CONTEXT_AND_LIFECYCLE_QUALIFIED_ORIGINAL_INITIAL_PREFIX_OPEN'
        d['next_action']=md['next_batch']
    perched=LEGACY/'PRIORITY04_PERCHED_DIAGNOSIS_RECEIPT.json'
    if perched.exists():
        pd=read(perched);d['manual_prefix_perched_diagnosis']=dict(receipt='integration/macro-complete01/'+perched.name,
          archive_sha256=pd['archive']['sha256'],scope=pd['scope'],statistics=pd['statistics'])
        d['status']='MANUAL_INITIAL_PREFIX_AND_PERCHED_DIAGNOSIS_PRESERVED_PARTIAL_TOP_IMPLEMENTED_QUALIFICATION_PENDING'
        d['next_action']=pd['next_batch']
    partial=LEGACY/'PRIORITY04_PARTIAL_PERCHED_RECEIPT.json'
    if partial.exists():
        pt=read(partial);d['partial_perched_tangent']=dict(receipt='integration/macro-complete01/'+partial.name,
          archive_sha256=pt['archive']['sha256'],scope=pt['scope'],statistics=pt['statistics'])
        d['status']='PARTIAL_PERCHED_TANGENT_CONTEXT_AND_LIFECYCLE_QUALIFIED_NEXT_SURFACE_REFUSAL_OPEN'
        d['next_action']=pt['next_batch']
    connection=LEGACY/'PRIORITY04_SURFACE_CONNECTION_CONTRACT_RECEIPT.json'
    if connection.exists():
        sc=read(connection);d['surface_connection_contract']=dict(receipt='integration/macro-complete01/'+connection.name,
          archive_sha256=sc['archive']['sha256'],scope=sc['scope'],statistics=sc['statistics'])
        d['status']='ORIGINAL_SURFACE_BOUNDARY_DEFECT_COMPONENT_CONFIRMED_CORE_RESTORATION_QUALIFICATION_PENDING'
        d['next_action']=sc['next_batch']
    surface_current=LEGACY/'PRIORITY04_SURFACE_CONNECTION_RECEIPT.json'
    if surface_current.exists():
        sx=read(surface_current);d['surface_connection_current_pond']=dict(receipt='integration/macro-complete01/'+surface_current.name,
          archive_sha256=sx['archive']['sha256'],scope=sx['scope'],statistics=sx['statistics'])
        d['status']='CORRECTED_SURFACE_SAME_STATE_AND_OWN_ORIGINAL_INITIAL_THREE_DAY_PREFIX_QUALIFIED_FULL_APPLICATION_OPEN'
        d['scope']=sx['scope'];d['next_action']=sx['next_batch']
    prefix_clock=LEGACY/'PRIORITY04_ORIGINAL_PREFIX_CLOCK_RECEIPT.json'
    if prefix_clock.exists():
        pc=read(prefix_clock);d['original_prefix_clock_refusal']=dict(receipt='integration/macro-complete01/'+prefix_clock.name,
          archive_sha256=pc['archive']['sha256'],scope=pc['scope'],statistics=pc['statistics'])
        d['status']='OWN_ORIGINAL_PREFIX_TO_DAY19_002_QUALIFIED_CLOCK_FRAME_AND_FEASIBLE_STEP_REPAIR_PENDING'
        d['scope']=pc['scope'];d['next_action']=pc['next_batch']
    rain_clock=LEGACY/'PRIORITY04_RAIN_CLOCK_RECEIPT.json'
    if rain_clock.exists():
        rc=read(rain_clock);d['origin_aware_rain_clock']=dict(receipt='integration/macro-complete01/'+rain_clock.name,
          archive_sha256=rc['archive']['sha256'],scope=rc['scope'],statistics=rc['statistics'])
        d['status']='ORIGIN_AWARE_RAIN_FRAME_AND_FEASIBLE_BOUNDARY_NATIVE_QUALIFIED_FRESH_ORIGINAL_PREFIX_PENDING'
        d['scope']=rc['scope'];d['next_action']=rc['next_batch']
    local_prefix=LEGACY/'PRIORITY04_LOCAL_CLOCK_PREFIX_RECEIPT.json'
    if local_prefix.exists():
        lp=read(local_prefix);d['origin_aware_original_initial_prefix']=dict(receipt='integration/macro-complete01/'+local_prefix.name,
          archive_sha256=lp['archive']['sha256'],scope=lp['scope'],statistics=lp['statistics'])
        d['status']='ORIGIN_AWARE_FIXED_SCHEDULER_ORIGINAL_INITIAL_THREE_DAY_PREFIX_AND_OWN_COLD_QUALIFIED_FULL_APPLICATION_OPEN'
        d['scope']=lp['scope'];d['next_action']=lp['next_batch']
    day67=LEGACY/'PRIORITY04_ORIGINAL_DAY67_RECEIPT.json'
    if day67.exists():
        q67=read(day67);d['original_prefix_day67']=dict(receipt='integration/macro-complete01/'+day67.name,
          archive_sha256=q67['archive']['sha256'],scope=q67['scope'],statistics=q67['statistics'])
        d['status']='ORIGINAL_INITIAL_WATER_PREFIX_TO_DAY67_AND_OWN_DAILY_NATIVE_QUALIFIED_PUBLIC_CORE_PROFILE_AND_FULL_APPLICATION_OPEN'
        d['scope']=q67['scope'];d['next_action']=q67['next_batch']
    write(p,d)
    p=integration/'CANONICAL_INPUT_SOURCE_RECONCILIATION.json';d=read(p)
    d['feature_source_delta']={x:hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in paths};write(p,d)
    p=LEGACY/'STATUS.json';d=read(p);d['PRIORITY04_ANDELST_COMPOUND']=record
    if surface.exists():d['PRIORITY04_SURFACE_ATOMIC_RUNTIME']=dict(receipt=surface.name,archive=s['archive']['path'],
      qualified='O0/O2rain, nonzero canopy and original dry interface; true rejection/rollback/retry/cold; standard native bytes preserved.',next_batch=s['next_batch'])
    if window.exists():d['PRIORITY04_FIRST_DRY_WINDOW']=dict(receipt=window.name,archive=w['archive']['path'],
      qualified=w['outcome'],negative_receipt='PRIORITY04_FIRST_WINDOW_RECEIPT.json',next_batch=w['next_batch'])
    if drainage.exists():
        d['PRIORITY04_DRAINAGE_GROUNDWATER']=dict(receipt=drainage.name,archive=g['archive']['path'],
          qualification=g['outcome'],supersession=g['supersession'],next_batch=g['next_batch'])
        if 'PRIORITY04_FIRST_DRY_WINDOW' in d:d['PRIORITY04_FIRST_DRY_WINDOW']['groundwater_disposition']=g['supersession']
    if rollback.exists():d['PRIORITY04_POST_SOLVE_RAIN_ROLLBACK']=dict(receipt=rollback.name,archive=r['archive']['path'],
      diagnostic_refusal=r['diagnostic_rejection'],all_owned_native_fields_exact=True,direct_smaller_retry_exact=True)
    if day.exists():d['PRIORITY04_FIRST_DAILY_CROP_BOUNDARY']=dict(receipt=day.name,archive=b['archive']['path'],
      outcome=b['outcome'],native=b['native'],next_batch=b['next_batch'])
    if bootstrap.exists():d['PRIORITY04_PRODUCTION_BOOTSTRAP']=dict(receipt=bootstrap.name,archive=app['archive']['path'],
      outcome=app['outcome'],next_batch=app['next_batch'])
    if native.exists():d['PRIORITY04_PRODUCTION_BOOTSTRAP_NATIVE']=dict(receipt=native.name,archive=own['archive']['path'],
      outcome=own['outcome'],origin=own['origin'],end=own['end'],next_batch=own['next_batch'])
    if following.exists():d['PRIORITY04_NEXT_ORIGINAL_WATER_DAY']=dict(receipt=following.name,archive=wet['archive']['path'],
      outcome=wet['outcome'],next_batch=wet['next_batch'])
    if capacity.exists():d['PRIORITY04_CAPACITY_THERMAL']=dict(receipt=capacity.name,archive=c['archive']['path'],
      outcome=c['outcome'],production_source_change=False,next_batch=c['next_batch'])
    if prescribed.exists():d['PRIORITY04_PRESCRIBED_CALENDAR']=dict(receipt=prescribed.name,archive=q['archive']['path'],
      outcome=q['outcome'],scope=q['scope'],open=q['open'],next_batch=q['next_batch'])
    if refusal.exists():d['PRIORITY04_FIRST_ORIGINAL_TRAJECTORY_REFUSAL']=dict(receipt=refusal.name,archive=z['archive']['path'],
      outcome=z['outcome'],actual_end_days=z['actual_end_days'],next_batch=z['next_batch'])
    if matrix.exists():d['PRIORITY04_MATRIX_ORIGIN_CONDUCTIVITY']=dict(receipt=matrix.name,archive=m['archive']['path'],
      outcome=m['outcome'],scope=m['scope'],next_batch=m['next_batch'])
    if lifecycle.exists():d['PRIORITY04_MATRIX_ORIGIN_LIFECYCLE']=dict(receipt=lifecycle.name,archive=lc['archive']['path'],
      outcome=lc['outcome'],scope=lc['scope'],next_batch=lc['next_batch'])
    if current.exists():d['PRIORITY04_CURRENT_MATRIX_ORIGIN_PREFIX']=dict(receipt=current.name,archive=cp['archive']['path'],
      outcome=cp['outcome'],scope=cp['scope'],next_batch=cp['next_batch'])
    if manual.exists():d['PRIORITY04_MANUAL_DARCY_VARIANT']=dict(receipt=manual.name,archive=md['archive']['path'],
      outcome=md['outcome'],scope=md['scope'],next_batch=md['next_batch'])
    if perched.exists():d['PRIORITY04_MANUAL_PREFIX_PERCHED_DIAGNOSIS']=dict(receipt=perched.name,archive=pd['archive']['path'],outcome=pd['outcome'],next_batch=pd['next_batch'])
    if partial.exists():d['PRIORITY04_PARTIAL_PERCHED_TANGENT']=dict(receipt=partial.name,archive=pt['archive']['path'],outcome=pt['outcome'],next_batch=pt['next_batch'])
    if connection.exists():d['PRIORITY04_SURFACE_CONNECTION_CONTRACT']=dict(receipt=connection.name,archive=sc['archive']['path'],outcome=sc['outcome'],next_batch=sc['next_batch'])
    if surface_current.exists():d['PRIORITY04_SURFACE_CONNECTION_CURRENT_POND']=dict(receipt=surface_current.name,archive=sx['archive']['path'],outcome=sx['outcome'],next_batch=sx['next_batch'])
    if prefix_clock.exists():d['PRIORITY04_ORIGINAL_PREFIX_CLOCK']=dict(receipt=prefix_clock.name,archive=pc['archive']['path'],outcome=pc['outcome'],next_batch=pc['next_batch'])
    if rain_clock.exists():d['PRIORITY04_ORIGIN_AWARE_RAIN_CLOCK']=dict(receipt=rain_clock.name,archive=rc['archive']['path'],outcome=rc['outcome'],next_batch=rc['next_batch'])
    if local_prefix.exists():d['PRIORITY04_ORIGIN_AWARE_ORIGINAL_PREFIX']=dict(receipt=local_prefix.name,archive=lp['archive']['path'],outcome=lp['outcome'],next_batch=lp['next_batch'])
    if day67.exists():d['PRIORITY04_ORIGINAL_PREFIX_DAY67']=dict(receipt=day67.name,archive=q67['archive']['path'],outcome=q67['outcome'],next_batch=q67['next_batch'])
    write(p,d)
if __name__=='__main__':main()
