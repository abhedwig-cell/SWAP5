"""Preserve actual post-solve refusal/rollback and direct smaller rain retry."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';bodies={};identities={};records={};maximum=0
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    load=lambda label:json.loads((raw/label/'result.json').read_text())
    for o in ('O0','O2'):
        for control,seq in (('reject','050'),('small','051')):
            label=f'rain-mass-{control}-{o}-{seq}';directory=raw/label;d=load(label);assert d['complete']
            records[label]=dict(sha256=sha(directory/'result.json'),complete=True)
            for path in directory.iterdir():
                if path.is_file():retain(path,'raw explicit post-solve rejection or direct small control')
            for row in d['objects']:
                if row.get('compiled_snapshot'):retain(row['compiled_snapshot'],'exact compiled source')
            maximum=max(maximum,*[c['seconds'] for c in d['runs'].values()])
            for mode in ('forcing-window-transition','forcing-window-transition-cold'):
                if control=='reject':
                    assert 'ANDELST_POST_SOLVE_REFUSAL ' in d['runs'][mode]['stdout']
                    assert (directory/(mode+'-final.bin-rollback-before.bin')).read_bytes()==(directory/(mode+'-final.bin-rollback-after.bin')).read_bytes()
                assert (raw/f'rain-mass-reject-{o}-050'/(mode+'-final.bin')).read_bytes()==(raw/f'rain-mass-small-{o}-051'/(mode+'-final.bin')).read_bytes()
    for control,seq in (('reject','050'),('small','051')):assert load(f'rain-mass-{control}-O0-{seq}')['files']==load(f'rain-mass-{control}-O2-{seq}')['files']
    assert maximum<20
    for name in ('andelst.py','andelst_initial_case.f90','preserve_rain_rollback.py'):retain(ROOT/'tests/macro_core'/name,'qualification source/recipe')
    retain(ROOT/'integration/macro-core-priority04/DRAINAGE_GROUNDWATER_CONTRACT.md','physical and diagnostic control contract')
    archive=a.destination/'PRIORITY04_RAIN_ROLLBACK_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='Actual rain onset from own accepted dry-window state, post-solve mass refusal, exact full-owner rollback and direct smaller retry; no full day/period.',
      diagnostic_rejection='Larger0.002day solve retains nonlinear criteria; only post-solve mass threshold1e-30and retry0force refusal. Assert actual HeadCalc, mass rejection and zero solver rejection. Ordinary allocated mass/retry policy is restored before accepting0.001day.',
      O0_O2_native_bytes_exact=True,all_owned_fields_native_before_after_exact=True,direct_smaller_retry_exact=True,own_accepted_cold_exact=True,
      end_days=.8674999999964493,maximum_native_seconds=maximum,final_native=load('rain-mass-small-O2-051')['files']['forcing-window-transition-final.bin'],
      supporting_receipt='PRIORITY04_DRAINAGE_GWL_RECEIPT.json',records=records,
      archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      next_batch='Original fixed crop/daily weather event, source intersections and canopy capacity before first day boundary.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (a.destination/'PRIORITY04_RAIN_ROLLBACK_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print('maximum_route_seconds',maximum)
if __name__=='__main__':main()
