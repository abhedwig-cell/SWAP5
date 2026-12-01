"""Preserve actual-provider inverse and derivative-union primitive controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_piecewise_hydraulics import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    a,b=[load(RAW/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['points']==b['points'] and a['boxes']==b['boxes'] and a['work']==b['work']<=20000
    assert all(r['returncode']==0 and r['seconds']<20 for r in [load(p) for p in RAW.glob('*-route.json')])
    kernel=Path(__file__).with_name('science03_piecewise_hydraulics.py');runner=Path(__file__).with_name('run_science03_piecewise_hydraulics.py')
    assert a['kernel_sha256']==b['kernel_sha256']==sha(kernel) and a['source_sha256']==b['source_sha256']==sha(runner)
    q=dict(status='SELECTED_PIECEWISE_NATIVE_HYDRAULIC_PRIMITIVES_QUALIFIED',source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        provider='ORIGINAL_NATIVE_EQUIVALENT_FACTORED_RETENTION_FIT_V1',O0_O2_native_points_and_interval_outputs_exact=True,
        layers=8,points=len(a['points']),seam_boxes=len(a['boxes']),work_each=a['work'],work_cap=20000,route_cap=20,
        reconstruction='Actual DRY inverse below the qualified retention seam; rational inverse above it. Native point agreement checked on every scalar inverse. Intervals split at retention seam and K cap; union retains all applicable branch values and derivatives.',
        derivative='Use simplified positive rational derivatives theta_prime=ab/(1+a*h)^2 and inverse_prime=ab/(ab-a*delta_theta)^2. Generic quotient interval AD loses cancellation and can include negative values in a wide box even though the exact derivative is positive. Original failed dependency control is retained.',
        points_native_theta_tolerance=2e-14,points_native_capacity_tolerance=2e-13,inverse_head_control_tolerance=2e-10,
        all_selected_storage_and_inverse_branch_derivatives_positive=True,
        max_route_seconds=max(load(p)['seconds'] for p in RAW.glob('*-route.json')),
        limitations=['Primitive source/constitutive controls only; no full-flux/crossover/time-event proof or seventh water step.',
            'Frozen-real interval branch unions and sampled native agreement are not a formal IEEE/native interval enclosure.',
            'Positive branch derivatives do not alone prove exact global continuity or a full-system root count across rounded coefficient seams.',
            'No saturation/phase, arbitrary hydraulic option, full-field or canonical admission.'],
        next='Compose these qualified constitutive primitives into the same selected water predictor, structural bound and old/new flux-event/cut proofs. Preserve nonlinear birth maps, new native/provider identity, unchanged caps and separate stock gates. Test the fixed next step.53515625 from the sixth own state, with independent flux/native/retry controls before further trajectory admission.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_PIECEWISE_HYDRAULICS_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for p in (kernel,runner,Path(__file__)):add('source/'+p.name,p)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_STABLE_RETENTION_FIT_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_PIECEWISE_HYDRAULICS_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_PIECEWISE_HYDRAULICS_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['piecewise_hydraulics_qualification']=output.name
    status['science03']['piecewise_hydraulics_preservation']='SCIENCE03_PIECEWISE_HYDRAULICS_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','points','seam_boxes','work_each')}));print(json.dumps(receipt))


if __name__=='__main__':run()
