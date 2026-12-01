"""Preserve complete selected geometry/history composition and root audits."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import zipfile
from run_science03_held_geometry import RAW
from run_science03 import RECORD,sha
from science03_held_geometry import Model


def run():
    qualifications=[json.loads((RECORD/('SCIENCE03_HELD_GEOMETRY_S'+str(s)+'_N'+str(n)+'.json')).read_text())
                    for n,s in ((8,.03),(16,.03),(32,.03),(8,0.))]
    reference=json.loads((RECORD/'SCIENCE03_HELD_GEOMETRY_CONTINUOUS_REFERENCE.json').read_text())
    native=json.loads((RAW/'O2-S0.03-N32.bin').read_bytes()[40:])
    final=native['state'];s0=native['identity']['s0']
    naive=final['epochs'][-1][1]*s0*math.sqrt(.5+final['time'])
    source=json.loads((RAW.parent/'shrink-O0.json').read_text())
    comparisons=[abs(Model.predicted(x['theta'])-(.05+x['dynamic'])) for x in source['results']
                 if x['layer']==1 and x['theta']>=.320705]
    assert max(comparisons)<1e-15
    followup=dict(status='CONSERVATIVE_HELD_GEOMETRY_HISTORY_COMPOSITION_QUALIFIED_SELECTED',
                  contract='SCIENCE03_HELD_GEOMETRY_CONTRACT.json',
                  result='Native soil layer1, fixed-reference matrix stock, water-held-open actual capacity, geometry-dependent contact area, full theoretical history feedback and both water ledgers now share one experimental accepted/trial owner on the fully wet branch.',
                  qualifications=['SCIENCE03_HELD_GEOMETRY_S'+str(s)+'_N'+str(n)+'.json' for n,s in ((8,.03),(16,.03),(32,.03),(8,0.))],
                  max_separate_stock_residual=max(q['max_separate_stock_residual'] for q in qualifications),
                  max_root_boxes=max(q['max_proof_boxes'] for q in qualifications),root_box_cap_unchanged=256,
                  max_route_seconds=max(q['seconds'][i] for q in qualifications for i in (0,1)),route_cap_seconds=20,
                  source_geometry_comparisons=len(comparisons),source_geometry_max_capacity_difference=max(comparisons),
                  actual_epoch_history_reference=final['reference'],wrong_current_gamma_reference=naive,
                  independent_reference='SCIENCE03_HELD_GEOMETRY_CONTINUOUS_REFERENCE.json',
                  independent_continuous_refinement_max=reference['refinement_difference_max'],
                  implicit_errors=reference['implicit_errors'],
                  source_range_correction='An initial experimental version used decimal-literal0.35 instead of the actual native exported thetaS-thetaR coefficient. Before-correction source/results retained; final source uses native coefficient for both SorpFac and theoretical laws and every selected route was requalified.',
                  source_optimizations='Original MOD_MvG compiled O0/O2, unchanged original O2 donor dependencies. Python composition is common; source-normal geometry map was separately compared to actual original macropore O0/O2 controls.',
                  safeguards='Each accepted head step has its own new full-AD real-equation certificate on the fully wet physical domain; no fixed-geometry derivative sign inherited. O0/O2 whole state/native exact; real one-box-budget UNKNOWN leaves failed owner immutable, smaller retry exact. Own cold followup and rejected-token replay/wrong-history/wrong-physics refusals pass.',
                  scope_limits=[
                      'One fully wet fixed material wall; no contact births/deaths or wetting-age-zero event.',
                      'Declared smax0.03 is a control parameter, not a claim of actual original Parlange calibration.',
                      'Original theoretical moisture normalization retained explicitly; its independent calibration/physical normalization remains open.',
                      'No saturation/desaturation, perched contacts, drainage/surface composition or multiple-cell/domain application here.',
                      'No formal IEEE/libm proof. Reconstructed real equations and actual native residual/mass gates are separate.',
                      'Epoch validation is O(history) per step; no long-run bounded-memory/production work-budget admission.',
                      'No original field period launched and no full-system root exclusion.'
                  ],production_changed=False,original_model_periods_launched=0,
                  original_day66_root='UNKNOWN',canonical_admission=False,full_macro_goal_achieved=False,
                  next_required_work=[
                      'Compose changing wet contact extent and material event births/deaths with the same geometry epochs and two water ledgers; retain independent domain history.',
                      'Derive the applicable contact/geometry residual enclosures, including capacity and memory feedback, before extending certified acceptance.',
                      'Resolve original theoretical moisture normalization and actual Parlange parameter identity; qualify saturation/topology and bounded history cost.',
                      'Integrate one complete conservative operator into existing architecture after relevant canonical reconciliation, then qualify original day65/66 and required full/independent applications.'
                  ])
    (RECORD/'SCIENCE03_HELD_GEOMETRY_FOLLOWUP.json').write_text(json.dumps(followup,indent=2)+'\n')
    entries=[];blobs={}
    def add(label,path):
        data=path.read_bytes();h=hashlib.sha256(data).hexdigest();member='blobs/'+h
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=h,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path)
    add('negative/held-before-source-range.zip',RAW.parent/'held-before-source-range.zip')
    for name in ('science03_held_geometry.py','run_science03_held_geometry.py','run_science03_held_reference.py','seal_science03_held_geometry.py',
                 'science03_native_interval.py','science03_original_soil.py','science03_coupled_path.py','science03_contact_memory.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for path in sorted(RECORD.glob('SCIENCE03_HELD_GEOMETRY_*.json')):
        if not path.name.endswith('PRESERVATION.json'):add('records/'+path.name,path)
    priors=[]
    for stem in ('SCIENCE03_NATIVE_ROOT','SCIENCE03_GEOMETRY','SCIENCE03_SHRINK'):
        prior=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/prior['archive'])==prior['sha256'];priors.append(prior)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=entries,required_prior_archives=priors,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=RECORD,text=True).strip())
    archive=RECORD/'SCIENCE03_HELD_GEOMETRY_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(entries),
                 blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_HELD_GEOMETRY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in followup.items() if k not in ('qualifications','scope_limits','next_required_work','implicit_errors')}));print(json.dumps(receipt))


if __name__=='__main__':run()
