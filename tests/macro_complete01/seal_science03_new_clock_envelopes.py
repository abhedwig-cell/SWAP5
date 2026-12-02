"""Preserve the budget-saving clock-envelope discriminator, not admission."""
import hashlib
import json
from pathlib import Path
import zipfile
from audit_science03_new_clock_envelopes import RAW
from run_science03 import RECORD,sha


def run():
    cases=[json.loads((RAW/(opt+'-result.json')).read_text()) for opt in ('O0','O2')]
    a,b=cases;assert a['rows']==b['rows'] and a['totals_cm']==b['totals_cm'] and a['work']==b['work']<=20000
    assert a['host_native_unchanged'] and b['host_native_unchanged']
    assert b['source_sha256']==sha(Path(__file__).with_name('audit_science03_new_clock_envelopes.py'))
    routes=[json.loads((RAW/(opt+'-route.json')).read_text()) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    low,high=[b['totals_cm'][label]['16'] for label in ('lower','upper')]
    assert low<b['sampled_new_excess_cm']<high
    width=high-low;assert width>4e-15
    q=dict(status='UNIFORM_CLOCK_ENVELOPES_REDUCE_WORK_BUT_FILL_RESIDUAL_QUOTA_NOT_MET',
        prior_diagnosis='SCIENCE03_CONTACT_TIME_DIAGNOSIS.json',input_native_sha256=b['source_native_sha256'],
        O0_O2_values_exact=True,host_native_unchanged=True,work=b['work'],max_route_seconds=max(r['seconds'] for r in routes),
        fixed_time_nodes=16,fixed_duration=b['duration'],new_excess_lower_numerical_cm=low,new_excess_upper_numerical_cm=high,
        numerical_envelope_width_cm=width,midpoint_half_width_cm=width/2,residual_quota_cm=2e-15,
        max_order_eight_sixteen_change_cm=max(abs(b['totals_cm'][label]['16']-b['totals_cm'][label]['8']) for label in ('lower','upper')),
        finding='The uniform derivative envelopes contain the previously evaluated new sorption contribution, using7759work units including original history preparation. Their midpoint uncertainty exceeds the existing root residual quota. Do not admit or replace the nonlinear common clock by either linear envelope.',
        next='Tighten the clock difference enclosure locally along the same future time interval, for example with a small derived piecewise bound on the derivative of the unchanged completed and current source sums. Preserve original nonlinear history and charge preparation and queries. Certify full contact topology and quadrature for the bounds, then combine with contact-aligned old-wall time integration within one unchanged proposal budget.',
        limitations=['Same fixed time-order-four16node rule; no outer time or continuous material qualification.',
            'This control uses a root scan and8/16Gauss numerical convergence. No formal topology or quadrature certificate is inferred.',
            'Separate assessor budget is not transferable to any admitted root proposal.'],
        production_changed=False,accepted_fill_state=False,saturation_native_committed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_NEW_CLOCK_ENVELOPE_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,bytes=len(data),sha256=digest));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('audit_science03_new_clock_envelopes.py','seal_science03_new_clock_envelopes.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=json.loads((RECORD/'SCIENCE03_CONTACT_TIME_PRESERVATION.json').read_text());assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_NEW_CLOCK_ENVELOPE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_NEW_CLOCK_ENVELOPE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['science03']['new_clock_envelope_diagnosis']=output.name
    status['science03']['new_clock_envelope_preservation']='SCIENCE03_NEW_CLOCK_ENVELOPE_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(q,indent=2));print(json.dumps(receipt))


if __name__=='__main__':run()
