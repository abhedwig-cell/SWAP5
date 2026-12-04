"""Preserve first-window driver negatives without promoting preliminary routes."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';bodies={};identities={};records={};rows=[]
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    for label in ('first-window-O0-028','first-window-O2-028','first-window-O2-029','first-window-O2-030','first-window-O0-031','first-window-O2-031'):
        directory=raw/label;d=json.loads((directory/'result.json').read_text())
        records[label]=dict(raw_complete=d['complete'],original_time_policy_qualified=False,result_sha256=sha(directory/'result.json'))
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw preparation or selected negative control; no whole-window qualification')
        for x in d['objects']:
            if x.get('compiled_snapshot'):retain(x['compiled_snapshot'],'exact compiled source')
        if label.endswith('031'):
            assert not d['complete'];c=d['runs']['forcing-window'];assert c['returncode']!=0
            data=[line.split() for line in c['stdout'].splitlines() if 'ANDELST_WINDOW_STAGE_MASS ' in line]
            assert int(data[-1][1])==13 and float(data[-1][5])>1e-9
            rows.append(dict(optimization=d['optimization'],stage=13,t0_days=float(data[-1][2]),dt_days=float(data[-1][3]),aggregate_mass_residual_cm=float(data[-1][5]),seconds=c['seconds']))
    assert rows[0]['aggregate_mass_residual_cm']==rows[1]['aggregate_mass_residual_cm']
    for name in ('andelst.py','andelst_initial_case.f90','preserve_first_window.py'):retain(ROOT/'tests/macro_core'/name,'driver source and preservation recipe')
    archive=a.destination/'PRIORITY04_FIRST_WINDOW_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='Bounded first forcing-window driver diagnosis; no qualified full forcing window/day/period',
      outcome='NOT_QUALIFIED_AGGREGATE_MASS_GATE',original_DTMAX_days=.002,selected_window_end_days=.8664999999964493,
      final_controls=rows,earlier_roles={
        '028':'Converged coarse outer request but omitted original DTMAX and selected strict fixture policy by mode-name error. Not original-input temporal qualification.',
        '029':'DTMAX restored; strict fixture policy still selected, rejected. Not failure of original-input criteria.',
        '030_031':'Original criteria and DTMAX both restored. Twelve outer intervals pass; stage13 at0.022141421356237312day accepted constituent transactions but aggregate residual1.696385061231414e-9cm exceeds unchanged1e-9global interval guard. Candidate is not committed by caller.'},
      scientific_interpretation='An accepted constituent transaction budget is not automatically an aggregate outer-interval budget. Diagnose accumulation and budget ownership before a general correction; do not loosen mass, retry, iteration or source criteria.',
      next_batch='Reconcile per-transaction and aggregate interval mass budgets at the FMR/canonical ownership boundary; retain original static crop and normal drainage mapping as remaining application prerequisites.',
      records=records,archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (a.destination/'PRIORITY04_FIRST_WINDOW_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(rows))
if __name__=='__main__':main()
