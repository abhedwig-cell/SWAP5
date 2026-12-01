"""Preserve complete moving-contact proofs and source/calibration identity."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_common_contact import RAW
from run_science03 import RECORD,sha


def run():
    qualifications=[json.loads((RECORD/('SCIENCE03_COMMON_CONTACT_N'+str(n)+'_'+tag+'.json')).read_text())
                    for tag in ('ACTUAL','PURE') for n in (8,16,32)]
    for tag in ('ACTUAL','PURE'):
        errors=[q['macro_reference_error'] for q in qualifications if q['pure']==(tag=='PURE')]
        assert all(x>y for x,y in zip(errors,errors[1:]))
    rows=[json.loads(path.read_text()) for path in sorted(RAW.glob('O*-N*-*.json')) if not path.name.endswith('route.json')]
    pure_invariant=[];native_bytes=[]
    for path in sorted(RAW.glob('O*-N*-pure.json')):
        r=json.loads(path.read_text());initial_theta=json.loads((RAW.parent/'common-contact-reference/O2.json').read_text())[0]['initial']['theta']
        pure_invariant.extend(abs(x['state']['matrix']/.95-initial_theta-x['state']['reference']) for x in r['trace'])
    for path in sorted(RAW.glob('O*-N*-*.bin')):native_bytes.append(path.stat().st_size)
    reference=json.loads((RECORD/'SCIENCE03_COMMON_CONTACT_REFERENCE_QUALIFICATION.json').read_text())
    followup=dict(status='COMMON_MEAN_REFERENCE_SPACE_TIME_RECEDING_OPERATOR_QUALIFIED_SELECTED',
                  baseline='c104323a7f',contract='SCIENCE03_COMMON_REFERENCE_CONTACT_CONTRACT.json',
                  implementation='tests/macro_complete01/science03_common_contact.py',
                  result='One common mean theoretical counter, actual native soil/Parlange/SorpFac/K bases, dynamic water-held-open capacity and moving partial wet wall now share one conservative accepted/trial owner. Positive time quadrature after u=sqrt(age) removes the fresh-event integrable singularity; spatial max is analytic at every time node.',
                  qualification=['SCIENCE03_COMMON_CONTACT_N'+str(n)+'_'+tag+'.json' for tag in ('ACTUAL','PURE') for n in (8,16,32)],
                  independent_reference='SCIENCE03_COMMON_CONTACT_REFERENCE_QUALIFICATION.json',
                  selected_time=reference['selected_unsaturated_implicit_end'],
                  pure_philip_mean_reference_invariant_max=max(pure_invariant),
                  macro_errors_actual=[q['macro_reference_error'] for q in qualifications if not q['pure']],
                  macro_errors_pure=[q['macro_reference_error'] for q in qualifications if q['pure']],
                  max_separate_stock_residual=max(q['separate_water_residual_max'] for q in qualifications),
                  max_proof_boxes=max(q['max_proof_boxes'] for q in qualifications),proof_box_cap=256,
                  max_route_seconds=max(s for q in qualifications for s in q['seconds']),route_cap=20,
                  exact_o0_o2_state_native_and_own_cold_followup=True,
                  fixed_work_unknown_immutable_and_smaller_retry_exact=True,
                  rejection_scope='Actual execution-budget refusal at one proof box, then same failed owner smaller retry and explicit rejected-proposal replay. This is not an original field-profile naturally occurring nonlinear rejection.',
                  memory=dict(fields=10,native_bytes_min=min(native_bytes),native_bytes_max=max(native_bytes),
                              result='Constant scalar field count for this one uniform surviving event. Complete future queries need common T plus event birth/S0/T_birth identity and present stocks/contact; no stored geometry epochs.',
                              limitation='No bounded-cohort count or full-profile long-run throughput claim for future multiple births/turning contact.'),
                  retained_negative='Pure-Philip pilot exposed floating cancellation in Wold+Mold-M even at unchanged native head. Reassociate as Wold+(Mold-M), mathematically identical; no stock/sign/residual guard relaxed. Before-fix source/failed routes/certificate and first actual routes retained. All selected final grids/variants requalified.',
                  scientific_scope='A mean-field compensation closure with a proven pure-Philip invariant and selected convergence to an independent continuous-time process. It is not a resolved 2D nonlinear diffusion model, the full original profile or final physical admission.',
                  production_changed=False,original_model_periods_launched=0,original_day66_root='UNKNOWN',
                  whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
                  next_required_work=[
                      'Define and qualify shared-mean-reference coupling for genuinely newborn/turning contact, including T_birth offsets and causal initial sorptivity. Do not compare local-strip references directly with common mean theta.',
                      'Compose saturation/desaturation, empty storage and perched/attached topology with one state and independent stock guards. Preserve physical clock meaning explicitly.',
                      'Qualify actual field-profile same-state convergence, process histories, rollback/native and full/independent applications after justified production composition and relevant canonical reconciliation.'
                  ])
    (RECORD/'SCIENCE03_COMMON_CONTACT_FOLLOWUP.json').write_text(json.dumps(followup,indent=2)+'\n')
    entries=[];blobs={}
    def add(label,path):
        data=path.read_bytes();h=hashlib.sha256(data).hexdigest();member='blobs/'+h
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=h,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path)
    add('negative/common-contact-before-stable-stock.zip',RAW.parent/'common-contact-before-stable-stock.zip')
    for name in ('science03_common_contact.py','run_science03_common_contact.py','seal_science03_common_contact.py',
                 'science03_native_interval.py','science03_held_geometry.py','science03_original_soil.py',
                 'science03_coupled_path.py','science03_contact_memory.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for path in sorted(RECORD.glob('SCIENCE03_COMMON_CONTACT_*.json')):
        if path.name.startswith('SCIENCE03_COMMON_CONTACT_REFERENCE_') or path.name.endswith('PRESERVATION.json'):continue
        add('records/'+path.name,path)
    add('records/SCIENCE03_COMMON_REFERENCE_CONTACT_CONTRACT.json',RECORD/'SCIENCE03_COMMON_REFERENCE_CONTACT_CONTRACT.json')
    priors=[]
    for stem in ('SCIENCE03_NATIVE_ROOT','SCIENCE03_REFERENCE_BASIS','SCIENCE03_COMMON_CONTACT_REFERENCE'):
        prior=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/prior['archive'])==prior['sha256'];priors.append(prior)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=entries,required_prior_archives=priors,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=RECORD,text=True).strip())
    archive=RECORD/'SCIENCE03_COMMON_CONTACT_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(entries),
                 blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[x['archive'] for x in priors])
    (RECORD/'SCIENCE03_COMMON_CONTACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in followup.items() if k not in ('qualification','next_required_work','result','rejection_scope','retained_negative','scientific_scope')}));print(json.dumps(receipt))


if __name__=='__main__':run()
