"""Preserve the first complete selected integrated-equation root proof."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_integrated_reference_candidate import RAW
from run_science03 import RECORD,sha


def run():
    a,b=[json.loads((RAW/(opt+'-result.json')).read_text()) for opt in ('O0','O2')]
    for key in ('candidate','info','certificate','proof_work','combined_work','real_equation_binding'):
        assert a[key]==b[key],key
    routes=[json.loads((RAW/(opt+'-route.json')).read_text()) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    assert a['selected_root_count']=='EXACTLY_ONE_ROOT'
    assert a['certificate']['numerical_bracket']['source'].endswith('no old end-rate root used')
    comparisons=[]
    with zipfile.ZipFile(RAW/'before-source-analytic-inverse.zip') as z:
        for opt,current in (('O0',a),('O2',b)):
            old=json.loads(z.read('raw/'+opt+'-result.json'))
            differences={k:abs(current['candidate'][k]-old['candidate'][k]) for k in ('head','matrix','macro','boundary','reference')}
            assert max(differences[k] for k in ('matrix','macro','boundary','reference'))<2e-14
            assert differences['head']<3e-8
            comparisons.append(dict(optimization=opt,differences=differences))
    q=dict(status='SELECTED_INTEGRATED_REAL_EQUATION_UNIQUE_ROOT_QUALIFIED_WATER_OWNER_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        implementation='tests/macro_complete01/science03_integrated_reference_candidate.py',
        proof='tests/macro_complete01/science03_integrated_reference_certificate.py',
        o0_o2_equation_state_certificate_exact=True,
        selected_context='Actual supplied own.5prefix, original native layer1, first retained small dt.0078125, static capacity and entirely surviving/growing material only.',
        conservative_candidate='One integrated native boundary ledger eliminates W; integrate the pointwise lateral max and nonlinear common sorption reference on the same theta/water path. Separate matrix and macro residuals remain independent checks.',
        root_certificate='All selected monotone-wetting/growing-support heads: source boundary bound excludes larger theta; the retained domain stays in native dry retention branch. Outward Gaussian value/AD bounds exclude other intervals and prove exactly one root by positive derivative and endpoint signs.',
        source_inverse='Invert the literal native dry retention expression; every intermediate head is checked against actual native theta and native K is obtained from the same counted query. Valid bounded iterative native inverse retained as comparison.',
        old_end_rate_root_not_used_to_solve=True,
        own_root_bracket='Intersection of endpoint mean-value enclosures from the actual certified positive derivative; no foreign or legacy runtime root oracle.',
        root_head=a['candidate']['head'],root_matrix=a['candidate']['matrix'],root_macro=a['candidate']['macro'],
        max_separate_stock_residual=max(abs(r['info'][k]) for r in (a,b) for k in ('matrix_residual','macro_residual')),
        max_external_stock_residual=max(abs(r['info']['external_residual']) for r in (a,b)),
        max_numeric_to_real_equation_binding_difference=max(r['real_equation_binding']['max_native_difference'] for r in (a,b)),
        interval_boxes=a['certificate']['boxes_used'],interval_box_cap=256,numerical_iteration_cap=64,
        max_combined_material_native_work=max(r['combined_work'] for r in (a,b)),work_cap=20000,
        work_scope='Proof preparation, all interval material/constitutive visits, numerical root native/material work and final real-equation binding share the20k limit. No extra budget for proof. Constant model initialization is separate setup.',
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        analytic_vs_original_native_inverse=comparisons,
        no_accepted_water_step=True,no_water_native_codec_claimed=True,
        limitations=['Frozen-real interval equation proof does not formally bound IEEE/libm errors; actual numerical residual and point binding checked separately.',
            'Only the static growing-support first-candidate domain is proved; shrinking support and phase crossing are separate required gates.',
            'No independent complete integrated-flux implementation, time/wall accuracy gate or full transient solution established yet.',
            'No coupled transactional water owner, full-water native continuation or genuine coupled rollback qualification yet.',
            'Current work margin is small; add deterministic immutable source preparation/reuse before extending history. Never raise budgets to admit the next regime.'],
        next='Qualify an independent integrated-flux/path control on this fixed candidate, then attach the same reference component to one complete water transaction/native owner. Prepare immutable old-source contributions once per proposal so continuing material history can be counted within unchanged budgets; qualify genuine coupled refusal/retry and own native continuation before extending phase/capacity domains.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert q['max_combined_material_native_work']<=20000 and q['max_separate_stock_residual']<2e-14
    output=RECORD/'SCIENCE03_INTEGRATED_REFERENCE_CANDIDATE_QUALIFICATION.json'
    output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for name in ('science03_integrated_reference_candidate.py','science03_integrated_reference_certificate.py',
                 'run_science03_integrated_reference_candidate.py','seal_science03_integrated_reference_candidate.py',
                 'science03_reference_history.py','science03_native_interval.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    priors=[]
    for stem in ('SCIENCE03_REFERENCE_HISTORY','SCIENCE03_ACTIVE_REFERENCE_PATH_DEFECT'):
        receipt=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/receipt['archive'])==receipt['sha256'];priors.append(receipt)
    archive=RECORD/'SCIENCE03_INTEGRATED_REFERENCE_CANDIDATE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_INTEGRATED_REFERENCE_CANDIDATE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']=q['status']
    status['current_hypothesis']='A self-contained nonlinear common-reference component is qualified O0/O2 with cold native and real128 checks. Its first conservative integrated water candidate now has a complete selected static-growth real-equation unique-root certificate, independent own bracket and separate stocks within unchanged20k/20second limits. Full water ownership/native/refusal, independent flux/time accuracy and broader topology/capacity/options remain open. Original full day66 root UNKNOWN; science RouteC.'
    status['science03']['integrated_reference_candidate_qualification']=output.name
    status['science03']['integrated_reference_candidate_preservation']='SCIENCE03_INTEGRATED_REFERENCE_CANDIDATE_PRESERVATION.json'
    status['next_action']=q['next']+' Existing production physics, all budgets and wider admission gates remain unchanged.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','root_head','max_separate_stock_residual','max_combined_material_native_work','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
