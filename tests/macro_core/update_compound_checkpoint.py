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
    write(p,d)
    p=integration/'CANONICAL_INPUT_SOURCE_RECONCILIATION.json';d=read(p)
    d['feature_source_delta']={x:hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in paths};write(p,d)
    p=LEGACY/'STATUS.json';d=read(p);d['PRIORITY04_ANDELST_COMPOUND']=record
    if surface.exists():d['PRIORITY04_SURFACE_ATOMIC_RUNTIME']=dict(receipt=surface.name,archive=s['archive']['path'],
      qualified='O0/O2rain, nonzero canopy and original dry interface; true rejection/rollback/retry/cold; standard native bytes preserved.',next_batch=s['next_batch'])
    if window.exists():d['PRIORITY04_FIRST_DRY_WINDOW']=dict(receipt=window.name,archive=w['archive']['path'],
      qualified=w['outcome'],negative_receipt='PRIORITY04_FIRST_WINDOW_RECEIPT.json',next_batch=w['next_batch'])
    write(p,d)
if __name__=='__main__':main()
