"""Preserve the first complete cut-aware water transaction, not field admission."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_cut_aware_water import RAW
from run_science03 import RECORD,sha


def run():
    a,b=[json.loads((RAW/(opt+'-result.json')).read_text()) for opt in ('O0','O2')]
    qa,qb=[json.loads((RAW/(opt+'-qualification.json')).read_text()) for opt in ('O0','O2')]
    assert a['status']==b['status']=='SELECTED_FULL_COUPLED_STEP_ACCEPTED'
    assert a['state']==b['state'] and a['info']==b['info'] and a['native_sha256']==b['native_sha256']
    assert qa['retry_state']==qb['retry_state'] and qa['retry_info']==qb['retry_info']
    for opt,r in (('O0',qa),('O2',qb)):
        assert r['refused_state_native_exact'] and r['direct_smaller_retry_native_exact'] and r['rejected_token_refused']
        assert r['cold_initial_native_step_exact'] and r['post_accept_native_roundtrip_exact']
        assert r['refusal']['work']==10001 and r['refusal']['root_trace'] and len(r['malformed_native_refused'])==6
        assert 'not yet qualified' in r['continuation_gate']
        assert (RAW/(opt+'-retry.bin')).read_bytes()==(RAW/(opt+'-direct.bin')).read_bytes()
    for suffix in ('initial','final','retry','direct'):
        assert (RAW/('O0-'+suffix+'.bin')).read_bytes()==(RAW/('O2-'+suffix+'.bin')).read_bytes()
    routes=[json.loads(p.read_text()) for p in RAW.glob('*-route.json')]
    assert len(routes)==4 and all(r['returncode']==0 and r['seconds']<20 for r in routes)
    q=dict(status='SELECTED_FIRST_CUT_AWARE_WATER_TRANSACTION_NATIVE_RETRY_QUALIFIED_CONTINUATION_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        implementation='tests/macro_complete01/science03_cut_aware_water.py',native='S3W00001',
        selected_context='Actual supplied own.5prefix, original native layer1, dt.0078125and direct smaller.00390625. Static/growing unsaturated first step only.',
        o0_o2_state_flux_history_native_exact=True,
        same_state_full_flux_acceptance=True,
        actual_acceptance='Darcy-only starting estimate has nonzero full residual. Three actual cut-aware full-flux evaluations close the current matrix residual; the last same-state full exchange closes both stocks. No stale correction or predictor state is committed.',
        max_separate_stock_residual=max(abs(r[k][field]) for r in ({'full':a['info'],'retry':qa['retry_info']},{'full':b['info'],'retry':qb['retry_info']}) for k in ('full','retry') for field in ('matrix_residual','macro_residual')),
        max_proposal_work=max(a['info']['work_evaluations'],b['info']['work_evaluations'],qa['retry_info']['work_evaluations'],qb['retry_info']['work_evaluations']),
        work_cap=20000,iteration_cap=64,interval_box_cap=256,
        structural_proof='Native dry-retention pressure interval and source alpha/positive-history premises give a positive continuous full-flux derivative lower bound. This is not a formal IEEE or discrete quadrature global-root proof.',
        genuine_budget_refusal=True,refusal_cap=10000,actual_refusal_work=10001,
        no_state_publication_on_refusal=True,rejected_token_replay_refused=True,direct_smaller_retry_and_accept_exact=True,
        self_contained_water_reference_native=True,cold_own_initial_native_step_exact=True,post_accept_native_roundtrip_exact=True,
        malformed_stock_boundary_pressure_reference_history_and_cache_refused=True,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        limitations=['First proposal from the anchor only; accepted-state next-step continuation is explicitly refused pending committed-source qualification.',
            'Independent source and prior fixed-path controls exist; a separate cut-aware whole-flux reference on this accepted endpoint remains required.',
            'No production or whole-field/native macro restart admission, full cold start or field-period qualification.'],
        next='Qualify an independent cut-aware whole-flux control at this accepted endpoint; then define and implement the committed-source end-age rule and a second real native continuation without resetting or averaging history. Preserve whole-proposal20k/20second limits and full same-state/mass/rollback guards.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert q['max_proposal_work']<=20000 and q['max_separate_stock_residual']<2e-14
    output=RECORD/'SCIENCE03_CUT_AWARE_WATER_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for name in ('science03_cut_aware_water.py','run_science03_cut_aware_water.py','qualify_science03_cut_aware_water.py',
                 'seal_science03_cut_aware_water.py','science03_flux_kink_control.py','science03_source_age_history.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    priors=[]
    for stem in ('SCIENCE03_BOUNDED_FLUX_CUT','SCIENCE03_SOURCE_AGE','SCIENCE03_NATIVE_ROOT'):
        receipt=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text());assert sha(RECORD/receipt['archive'])==receipt['sha256'];priors.append(receipt)
    archive=RECORD/'SCIENCE03_CUT_AWARE_WATER_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_CUT_AWARE_WATER_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['stage']=q['status']
    status['science03']['cut_aware_water_qualification']=output.name;status['science03']['cut_aware_water_preservation']='SCIENCE03_CUT_AWARE_WATER_PRESERVATION.json'
    status['current_hypothesis']='The first cut-aware conservative water proposal now has one complete water/reference transaction and self-contained native. Actual full flux closes both stocks at the same endpoint; O0/O2, real work refusal, direct smaller retry, token rejection and cold own initial-native step are exact within17620work/20seconds. Committed-source continuation and independent cut-aware whole-flux validation remain open before broader physical/field/canonical gates. Original full day66 root UNKNOWN; science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_proposal_work','max_separate_stock_residual','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
