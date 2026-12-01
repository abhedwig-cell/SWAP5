"""Preserve isolated native factored-fit qualification and pristine controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_stable_retention_fit import RAW,ORIGINAL
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    a,b=[load(RAW/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['rows']==b['rows'] and a['work']==b['work']<=20000
    assert all(r['dry_saturated_and_all_conductivity_controls_exact'] and r['all_selected_inverse_controls_pass'] for r in (a,b))
    routes=[load(p) for p in RAW.glob('*-route.json')]
    builds=[load(RAW/(opt+'-build.json')) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    assert all(row['returncode']==0 and row['seconds']<20 for build in builds for row in build['logs'])
    assert a['source_sha256']==b['source_sha256']==sha(Path(__file__).with_name('run_science03_stable_retention_fit.py'))
    q=dict(status='ISOLATED_NATIVE_EQUIVALENT_FACTORED_RETENTION_FIT_QUALIFIED_SELECTED_EIGHT_LAYERS',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        physical_contract='SCIENCE03_PREPARED_RETENTION_CONTRACT.json',
        change='Exactly one original coefficient numerator: expanded t105^2-2*t105*theta_s+theta_s^2 becomes (t105-theta_s)^2. Exact-real equations, original parameters, branch conditions, a coefficient, conductivity and storage functions remain structurally identical. This removes cancellation in b rather than fitting a new contact law.',
        scope=builds[0]['scope'],O0_O2_control_values_exact=True,layers=8,work_each=a['work'],work_cap=20000,route_cap=20,
        max_original_theta_jump=a['max_old_theta_jump'],max_factored_theta_jump=a['max_new_theta_jump'],
        max_factored_capacity_jump=a['max_new_capacity_jump'],
        dry_and_saturated_native_controls_exact=True,all_conductivity_controls_exact=True,
        independent='Decimal80 reconstruction of the original normalized MvG seam value/derivative and exact-real rational-fit coefficients, compared with the factored native value/capacity at selected unsaturated points. Actual native inverse is checked on the retained rational branch.',
        rows=a['rows'],max_route_seconds=max(r['seconds'] for r in routes),
        max_compile_link_command_seconds=max(row['seconds'] for build in builds for row in build['logs']),
        pristine_source_sha256=sha(ORIGINAL),patched_source_sha256=builds[0]['original_source_sha256'],
        native_libraries=[dict(optimization=build['optimization'],sha256=build['library_sha256'],path=build['library']) for build in builds],
        limitations=['Only the selected eight original layer parameter sets; no claim for hysteresis, tables, freezing, alternate retention models or every native option.',
            'O0/O2 concerns the actual modified original module and retained common donor pool, not whole-model builds.',
            'No complete-water/cut solve across the seam or production/canonical/provider migration admitted by these controls.',
            'No claim that this small original coefficient defect causes the original day66 failure.'],
        next='Construct the selected piecewise native inverse and derivative enclosure for DRY/rational retention and the separate K cap at h_entry, using the qualified isolated provider. Qualify against actual source/native values and retain explicit coefficient/provider identity. Then test the same seventh own step with complete nonlinear birth history,20k/20second caps and independent full-flux/native/retry controls before any phase/time/grid/field admission.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_STABLE_RETENTION_FIT_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt,build in zip(('O0','O2'),builds):
        root=Path(build['library']).parent
        assert sha(root/'soil.dll')==build['library_sha256'] and sha(Path(build['source']))==build['original_source_sha256']
        for p in sorted(root.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(root).as_posix(),p)
    for name in ('run_science03_stable_retention_fit.py','seal_science03_stable_retention_fit.py','science03_soil_probe.f90'):
        add('source/'+name,Path(__file__).with_name(name))
    add('original/MOD_MvG_functions.f90',ORIGINAL);add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_PREPARED_HISTORY_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_STABLE_RETENTION_FIT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_STABLE_RETENTION_FIT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['stable_retention_fit_qualification']=output.name
    status['science03']['stable_retention_fit_preservation']='SCIENCE03_STABLE_RETENTION_FIT_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_original_theta_jump','max_factored_theta_jump','max_factored_capacity_jump')}));print(json.dumps(receipt))


if __name__=='__main__':run()
