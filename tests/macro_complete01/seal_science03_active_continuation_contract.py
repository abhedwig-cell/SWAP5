"""Preserve complete selected active continuation root/source/contact guards."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_active_continuation_contract import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    cases=[];routes=[]
    for denominator in (2048,4096):
        pair=[load(RAW/(f'{opt}-{denominator}-result.json')) for opt in ('O0','O2')]
        for value in pair:
            assert value['status']=='COMPLETE_SELECTED_ACTIVE_CONTINUATION_ROOT_AND_CONTACT_CONTRACT_DERIVED'
            assert value['source_sha256']==sha(Path(__file__).with_name('audit_science03_active_continuation_contract.py'))
            assert value['work']==180<=20000 and D(value['early_domain_residual_upper'])<0
            assert D(value['remaining_residual_derivative_lower'])>0
            for name in ('finite8_source_time_margin','new_age_derivative_margin','old_birth_age_derivative_margin',
                    'inherited_whole_Darcy_margin','old_first_deep_Darcy_margin','initial_outer_log_ratio_derivative_margin','later_whole_old_Darcy_margin'):
                assert D(value[name][0])>0
            route=load(RAW/(f"{value['optimization']}-{denominator}-route.json"))
            assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
        def core(v):return {k:x for k,x in v.items() if k not in ('optimization','seconds')}
        assert core(pair[0])==core(pair[1]);cases.append(core(pair[1]))
    q=dict(status='SELECTED_ACTIVE_CONTINUATION_COMPLETE_CONTINUUM_CONTRACT_DERIVED_FLUX_IMPLEMENTATION_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        O0_O2_native_provider_contract_bounds_exact=True,cases=cases,
        route_cap_seconds=20,work_cap=20000,max_route_seconds=max(r['seconds'] for r in routes),
        root_scope='Every physical growing unsaturated endpoint is bounded by water inventory. Whole potential integrals exclude the entire initial deficit domain; the remaining complete domain has strictly positive full max-law residual derivative. Opposite sign at the water upper bound gives one selected continuum continuation root. This is not a sampled root or a whole-field result.',
        contact_scope='Inherited activated wall is wholly Darcy. Completed active material and current new material have strict scaled age derivatives. The old-top/new-oldest contact has one outer time cut in the initial2percentband, with the whole old wall Darcy thereafter. Full spatial/time support is covered by the recorded bounds, not a node-only scan.',
        clock_scope='Finite8node positive-time production follows from an explicit weighted minimum even at zero endpoint deficit. Nonlinear source increments are monotone in endpoint deficit; lower/upper derivatives bound the actual common history for flux assessment only. Physical wet age, original activation time, published active counter, complete source recipes and closed reference stay distinct. Recentered evaluation is not reactivation.',
        implementation_gate='Compute the integrated complete max-law flux with these whole-support guards and nonlinear reference derivative envelopes inside one20kproposal counter. If the flux interval is too wide, derive tighter clock bounds or evaluate the original clock within the same budget; never prescribe an affine physical reference or borrow an independent assessment budget. Independently qualify separate exchange/water and actual active source reconstruction before native continuation.',
        accepted_active_water_followup=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        limitations=cases[0]['limitations'],
        next='Implement integrated active continuation from the exact first active native with one original activation and nonlinear source history. Qualify full flux/inventory/root intervals and actual source counter, then active native followup, real rejection/rollback/direct smaller retry and cold continuation. Preserve full migration scope.')
    output=RECORD/'SCIENCE03_ACTIVE_CONTINUATION_CONTRACT.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        content=path.read_bytes();digest=hashlib.sha256(content).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(content)));blobs[member]=content
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('audit_science03_active_continuation_contract.py','seal_science03_active_continuation_contract.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ACTIVE_RELEASE_NATIVE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ACTIVE_CONTINUATION_CONTRACT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,content in blobs.items():z.writestr(member,content)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            content=z.read(row['member']);assert len(content)==row['bytes'] and hashlib.sha256(content).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ACTIVE_CONTINUATION_CONTRACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['active_continuation_contract']=output.name
    status['science03']['active_continuation_contract_preservation']='SCIENCE03_ACTIVE_CONTINUATION_CONTRACT_PRESERVATION.json'
    status['stage']='SELECTED_ACTIVE_NATIVE_PASSED_COMPLETE_ACTIVE_CONTINUATION_CONTRACT_DERIVED'
    status['current_hypothesis']='Own first active native and actual rollback/direct smaller retry are qualified. Full frozen-real guards now establish one continuation root over the water-bounded physical domain, monotone original finite8clock production and complete old/new age/time contact topology at two selected durations. Flux evaluation and native water continuation remain open. No active epoch reset or affine physical clock is authorized. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','O0_O2_native_provider_contract_bounds_exact','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
