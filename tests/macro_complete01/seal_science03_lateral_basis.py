"""Assess and preserve lateral-basis and saturation-boundary discriminators."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_saturation_boundary import RAW
from run_science03_unified_contact import RAW as UNIFIED
from run_science03_geometry import RES,REFERENCE
from run_science03 import RECORD,sha
from science03_original_soil import Soil
from science03_unified_contact import Model
from run_science03_common_contact_reference import SOILS


def run():
    native=[];errors=[];costs=[]
    for tag in ('literal','intrinsic'):
        a,b=[json.loads((RAW/(o+'-lateral-'+tag+'.json')).read_text()) for o in ('O0','O2')]
        assert a['rows']==b['rows']
        for row in a['rows']:
            v=row['values']
            if row['kind']=='S':assert abs(v[-1]-1)<2e-14
            elif v[1]==-.000001:assert v[-1]==0  # Original air-entry gate retained.
            else:
                target=v[0] if tag=='literal' else 1.
                errors.append(abs(v[-1]-target));assert errors[-1]<2e-14
        for r in (a,b):
            cost=sum(x['seconds'] for x in r['build'])+r['run']['seconds'];assert cost<20;costs.append(cost)
        native.append(dict(tag=tag,rows=a['rows']))
    boundary=[json.loads((RAW/(o+'.json')).read_text()) for o in ('O0','O2')]
    assert boundary[0]['event']==boundary[1]['event']
    assert boundary[0]['time_trace']==boundary[1]['time_trace']
    cases=[]
    for n,mode in ((8,'pulse'),(16,'pulse'),(8,'pure')):
        label='-N'+str(n)+'-'+mode+'-end_rate-intrinsic'
        a,b=[json.loads((UNIFIED/(o+label+'.json')).read_text()) for o in ('O0','O2')]
        assert a['final']==b['final'] and a['native_sha256']==b['native_sha256']
        for r in (a,b):
            assert r['rejection']['old_state_unchanged'] and r['rejection']['direct_smaller_retry_exact']
            assert r['own_cold_followup_exact'] and r['own_final_cold_extension_exact']
            costs.append(r['seconds']);cases.append(r)
        if mode=='pure':
            prior=json.loads((UNIFIED/('O2-N8-pure-end_rate.json')).read_text())
            assert a['final']==prior['final']
    # Current optional basis does not alter the accepted comparison identity.
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    for opt in ('O0','O2'):
        soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
        m=Model(soil,calibration,True,True,.001,((.1,.05),(.25,0.)),'end_rate')
        payload=(UNIFIED/(opt+'-N8-pulse-end_rate.bin')).read_bytes()
        old=m.restore(payload);assert m.native(old)==payload
        new,_=m.advance(old,.2+(.1/8)/4)
        assert m.native(new)==(UNIFIED/(opt+'-N8-pulse-end_rate-extension.bin')).read_bytes()
    q=dict(status='INTRINSIC_LATERAL_BASIS_CORRECTION_QUALIFIED_SELECTED_INTERFACES_AND_OWNER',
        baseline='100ad72845',contract='SCIENCE03_LATERAL_BASIS_CONTRACT.json',
        source_interface_controls=native,max_ratio_error=max(errors),o0_o2_interfaces_exact=True,
        candidate_owner_routes=len(cases),o0_o2_state_native_exact=True,pure_limit_unchanged=True,
        qualified_source_basis_native_and_followup_unchanged=True,
        exact_own_native_rollback_direct_retry=True,
        max_separate_stock_residual=max(abs(x['info'][k]) for r in cases for x in r['trace'] for k in ('matrix_residual','macro_residual')),
        max_owner_work=max(x['info']['work_evaluations'] for r in cases for x in r['trace']),work_cap=20000,
        max_selected_route_seconds=max(costs),route_cap=20,
        saturation_left_boundary=dict(time_bracket=boundary[0]['event_time_bracket'],
            residual=boundary[0]['event_balance_residual'],
            finite_philip_left_rate=boundary[0]['absorption_left_rate'],
            scope=boundary[0]['scope'],accepted_state_unchanged=True,
            root_count_and_causal_first_event='UNKNOWN',saturated_continuation='NOT_IMPLEMENTED'),
        negative_control='First lateral probe called PARLANGE before initializing thetaS/thetaR. It produced NaNs; retained as invalid driver evidence and excluded. Correct initialization and finite-value assertions precede all accepted comparisons.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',
        whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_LATERAL_BASIS_QUALIFICATION.json').write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def data(label,value):
        digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    def add(label,path):data(label,path.read_bytes())
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for p in sorted(UNIFIED.glob('*intrinsic*')):
        if p.is_file():add('unified/'+p.name,p)
    for opt in ('O0','O2'):
        for folder in sorted(Path(RES[opt]['path']).glob('worker-science03-lateral-basis*')):
            for p in sorted(folder.rglob('*')):
                if p.is_file():add('build/'+opt+'/'+folder.name+'/'+p.relative_to(folder).as_posix(),p)
    names=('audit_science03_saturation_boundary.py','run_science03_lateral_basis.py','science03_lateral_basis_probe.f90',
           'science03_unified_contact.py','run_science03_unified_contact.py','seal_science03_lateral_basis.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    # Recover the exact failed source bytes and verify their observed identity.
    invalid=json.loads((RAW/'O2-lateral-invalid-parlange-initialization.json').read_text())
    p=Path(__file__).with_name('science03_lateral_basis_probe.f90')
    value=p.read_bytes();value=b''.join(line for line in value.splitlines(keepends=True) if b'thetas=.405d0;thetar=.055d0;h=-100d0' not in line)
    assert hashlib.sha256(value).hexdigest()==invalid['sources'][str(p)]
    data('invalid-source/driver-before-parlange-initialization.f90',value)
    for name in ('macropore.f90','macrorate.f90','soilwater.f90'):
        add('original-source/'+name,REFERENCE/'build/swap-selected'/name)
    for p in sorted(RECORD.glob('SCIENCE03_LATERAL_BASIS_*.json')):
        if not p.name.endswith('PRESERVATION.json'):add('records/'+p.name,p)
    priors=[]
    for stem in ('SCIENCE03_UNIFIED_CONTACT','SCIENCE03_NATIVE_ROOT','SCIENCE03_REFERENCE_BASIS'):
        r=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text());assert sha(RECORD/r['archive'])==r['sha256'];priors.append(r)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    archive=RECORD/'SCIENCE03_LATERAL_BASIS_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_LATERAL_BASIS_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']='SCIENCE03_INTRINSIC_LATERAL_BASIS_AND_SATURATION_LEFT_BOUNDARY_QUALIFIED_SELECTED'
    status['current_hypothesis']='Native interface controls confirm the documented lateral intrinsic-K law is suppressed by the fixed vertical matrix-area factor in original ABSORPTION while SATFLOW is not. A minimal experimental basis correction restores the documented ratios; six one-owner pulse/pure O0/O2 routes retain inventories/native/rollback/retry, and the unchanged source-basis native continuation remains exact. The new saturation left boundary has finite nonzero Philip absorption and must be an explicit constrained pressure event. No saturated/desaturated history contract is yet admitted; original full day66 root remains UNKNOWN and whole production science RouteC.'
    status['next_action']='Compose saturation/pressure and desaturation sorption-memory contracts for the same intrinsic-basis material owner, with applicable root/phase checks. The current read-only h=0 solve is not a causal first-event proof. Retain the original perched criterion, dry-wall seepage options and all state/budget contracts; no full field period before independent composition qualification. Reconcile canonical before integration, then qualify day65/66/full481-day/cold and an independent application.'
    status['science03']['lateral_basis_qualification']='SCIENCE03_LATERAL_BASIS_QUALIFICATION.json'
    status['science03']['lateral_basis_preservation']='SCIENCE03_LATERAL_BASIS_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_ratio_error','max_owner_work','max_separate_stock_residual','max_selected_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
