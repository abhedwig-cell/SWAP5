"""Preserve selected frozen-real integrated release root/contact derivation."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_integrated_release_contract import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    results=[];routes=[]
    for denominator in (1024,2048):
        pair=[load(RAW/(f'{opt}-{denominator}-result.json')) for opt in ('O0','O2')]
        for value in pair:
            assert value['work']==154<=20000 and value['status']=='SELECTED_INTEGRATED_FIRST_RELEASE_ROOT_AND_CONTACT_CONTRACT_DERIVED'
            from decimal import Decimal as D
            assert D(value['saturated_candidate_head_cm'][1])<0
            assert D(value['excluded_early_deficit_residual_upper_cm'])<0
            assert D(value['root_residual_derivative_lower'])>0
            assert D(value['young_age_scaled_derivative_positive_margin'][0])>0
            assert D(value['outer_old_top_log_ratio_derivative_upper'])<0
            assert D(value['old_deep_Darcy_margin'][0])>0 and D(value['old_top_final_Darcy_margin'][0])>0
            route=load(RAW/(f"{value['optimization']}-{denominator}-route.json"))
            assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
            assert value['source_sha256']==sha(Path(__file__).with_name('audit_science03_integrated_release_contract.py'))
        def core(v):return {k:x for k,x in v.items() if k not in ('optimization','seconds')}
        assert core(pair[0])==core(pair[1]);results.append(core(pair[1]))
    q=dict(status='SELECTED_INTEGRATED_RELEASE_ROOT_AND_CONTACT_CONTRACT_DERIVED_IMPLEMENTATION_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        O0_O2_native_provider_contract_bounds_exact=True,cases=results,max_route_seconds=max(r['seconds'] for r in routes),
        route_cap_seconds=20,work_cap=20000,
        negative_control='The first conservative upper bound on the wider0..dU/4exclusion interval was insufficient. Its source and failing pre-model audit route are retained in quarter-domain-bound-not-sufficient.zip. Restricting that proof interval to0..dU/8gives the strict negative bound while the derivative proof covers the remaining domain. No physics, forcing, residual criteria or integration budget changed; no nonexistence conclusion follows from the failed bound.',
        implementation_gate='Implement the located outer contact cut and unique young-age cut with the same linear stock path, actual nonlinear Tbirth=K*b^p and max law. Independently qualify full integrated exchange and separate inventories before admitting active native state. New epoch/physical wet memory and own cold continuation must remain explicit.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=results[0]['limitations'],
        next='Implement and independently qualify the first integrated drainage step under this derived release contract, then extend and qualify active-epoch native continuation/rollback/retry. Full source/time/spatial/geometry/options/architecture/canonical and original field applications remain.')
    output=RECORD/'SCIENCE03_INTEGRATED_RELEASE_CONTRACT.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('audit_science03_integrated_release_contract.py','seal_science03_integrated_release_contract.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_CLOSED_FILL_PHASE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_INTEGRATED_RELEASE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_INTEGRATED_RELEASE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['integrated_release_contract']=output.name
    status['science03']['integrated_release_preservation']='SCIENCE03_INTEGRATED_RELEASE_PRESERVATION.json'
    status['stage']='SELECTED_CLOSED_FILL_NATIVE_PASSED_INTEGRATED_RELEASE_CONTRACT_DERIVED'
    status['current_hypothesis']='Selected closed fill and saturated continuation are native/rollback/retry/cold-start qualified. For an explicit post-fill process-control boundary jump, negative algebraic saturated pressure now justifies release. Frozen-real bounds give exactly one integrated unsaturated drainage root and complete simple contact topology for two selected durations. No drainage flux/root/native state has yet been evaluated or admitted. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','O0_O2_native_provider_contract_bounds_exact','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
