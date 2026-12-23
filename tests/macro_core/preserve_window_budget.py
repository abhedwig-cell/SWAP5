"""Preserve the selected dry window and mathematical interval budget allocation."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';bodies={};identities={};records={};results=[];stats=[]
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    for label in ('first-window-O2-032','first-window-O0-033','first-window-O2-033'):
        directory=raw/label;d=json.loads((directory/'result.json').read_text());records[label]=dict(complete=d['complete'],sha256=sha(directory/'result.json'))
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw selected execution;032is a retained insufficient residual/budget coupling negative')
        for x in d['objects']:
            if x.get('compiled_snapshot'):retain(x['compiled_snapshot'],'exact compiled source')
        if label.endswith('033'):
            assert d['complete'] and d['interval_mass_budget_allocated'];results.append(d)
            data=[line.split() for line in d['runs']['forcing-window']['stdout'].splitlines() if 'ANDELST_WINDOW_STAGE_MASS ' in line]
            assert len(data)==435 and max(float(x[3]) for x in data)<=.002
            assert abs(float(data[-1][2])+float(data[-1][3])-.8664999999964493)<1e-15
            stats.append(dict(optimization=d['optimization'],outer_intervals=len(data),maximum_outer_mass_residual_cm=max(abs(float(x[5])) for x in data),
              signed_sum_outer_mass_residual_cm=sum(float(x[5]) for x in data),
              maximum_native_seconds=max(c['seconds'] for c in d['runs'].values())))
    assert results[0]['files']==results[1]['files']
    for name in ('andelst.py','andelst_initial_case.f90','preserve_window_budget.py'):retain(ROOT/'tests/macro_core'/name,'qualification source/recipe')
    archive=a.destination/'PRIORITY04_WINDOW_BUDGET_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='First authentic dry rain/ET source window with original initial soil/macro/root and Cauchy inputs; initial explicit zero ordinary-drain sink retained. Not integral Andelst/day/period or normal-drainage qualification.',
      outcome='SELECTED_DRY_WINDOW_QUALIFIED_WITH_EXPLICIT_DERIVED_NUMERICAL_POLICY',
      end_days=.8664999999964493,original_DTMAX_days=.002,initial_outer_step_days=.0001414213562373095,
      budget_contract='Outer depth budget1e-9cm; at most16transactions: allocate6.25e-11cm each. At each outer interval dt set local rate residual<=min(original,allocated/(112*dt)), total rate residual<=min(original,allocated/dt). All constraints tighten; original30iterations/4backtracks/4retries/16substeps/dtmin/head/pond gates remain.',
      implementation_scope='Explicit application-driver numerical policy in selected caller; no new production solver algorithm or parameter/state layout. General production policy integration still to reconcile.',
      independent_matrix_macro_each_accepted_child=True,initial_canopy_and_rain_zero=True,
      O0_O2_native_bytes_exact=True,initial_cold_full_window_exact=True,final_native=results[0]['files']['forcing-window-final.bin'],statistics=stats,
      negative_roles='032shows stricter post-solve transaction mass gate alone cannot compensate for original looser rate residuals.028/029/030/031retain separate time-policy and aggregate-mass findings in PRIORITY04_FIRST_WINDOW_RECEIPT.json.',
      records=records,archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      next_batch='Map ordinary drainage and original fixed crop, reconcile production numerical budget ownership, and qualify actual rain source-window transition with own accepted cold continuation before day/period.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (a.destination/'PRIORITY04_WINDOW_BUDGET_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
