"""Preserve the required nonlinear material-reference state contract."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_active_reference_cycle import RAW
from run_science03 import RECORD,sha


def run():
    raw=RAW.parent/'active-reference-birth-map'
    a,b=[json.loads((raw/(opt+'-64-result.json')).read_text()) for opt in ('O0','O2')]
    assert a['rows']==b['rows']
    routes=[json.loads((raw/(opt+'-route.json')).read_text()) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    difference=max(r['max_actual_birth_reference_difference_from_linear_endpoints'] for r in a['rows'])
    assert difference>5e-8 and max(a['queries'],b['queries'])<=20000
    contract=dict(status='NONLINEAR_BIRTH_REFERENCE_NATIVE_CONTRACT_REQUIRED_BEFORE_TIME_OPERATOR_IMPLEMENTATION',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        evidence=dict(o0_o2_exact=True,selected_path_dt=.0078125,wall_orders=[8,16],time_order=8,
            max_birth_reference_difference_from_linear_endpoints=difference,max_work=max(a['queries'],b['queries']),
            work_cap=20000,max_route_seconds=max(r['seconds'] for r in routes),route_cap=20),
        finding='Even this short prescribed path has common T(birth) differing from linear endpoint interpolation by more than5e-8. Existing Birth.reference0/reference1 cannot exactly encode the future time-integrated common-reference law. This is a new operator state requirement, not corruption of the qualified old end-rate codec.',
        selected_domain='Immutable actual own.5process prefix, original layer1/native parameters, static capacity.05, F.95, Gamma.4sqrt(.95), positive forcing until1.3, fully surviving old wet strips and growing new support only. No cold-start/full-profile equivalence inherited.',
        exact_future_reference='T(t)=T_anchor+(Gamma/F)*[integral_old S0(x)*(sqrt(t-b(x))-sqrt(anchor-b(x)))dx+integral_new,b(x)<=t S0(x)*sqrt(t-b(x))dx]. Prefix birth-reference maps remain the supplied initial condition. Each future strip uses Tbirth=T(birth_time), not interpolation between T endpoints.',
        minimal_markov_state=dict(physical='Current M,W,theta,head,time,boundary ledger,capacity,height,revision and complete surviving material theta/time/geometry maps.',
            epoch_anchor='Immutable active-epoch anchor time,T_anchor,identity and exact old material support at anchor; distinguish frozen prefix Tbirth maps from future analytic common-reference maps.',
            future_materials='Geometry/birth-time and theta-birth maps plus explicit reference-law tag. Reconstruct their Tbirth by the common history functional. T0/T1 may be retained as checked caches/witnesses, never treated as sufficient interpolation data.',
            theory_sources='Retain every contribution needed to reconstruct T at all future birth times. In selected monotone growth, anchor support and all subsequent material frames suffice without a recursive pointer to past owner objects.',
            closed_history='At proved saturation close the epoch into its own retained total; retain physical wet births. Further desaturation/reactivation needs its separately qualified source/activation map and cannot inherit an initial-epoch formula.',
            caches='Caches are derived, identity-bound and discardable; native restoration must reconstruct the same functional without external runtime files or a hidden retained owner.'),
        explicit_refusals=['Old-strip clipping/drying, receding and rewetting support, changing capacity/Gamma and held-open geometry.',
            'Unqualified absorption activation/epoch reset, independent soil options and multi-cell/perched-attached topology.',
            'Unknown reference-law tag, changed anchor/input/forcing identity, incomplete material source history, or exhausted numerical/work budget.'],
        candidate_contract='Integrate actual native vertical boundary flux and pointwise lateral max along the same physical path. Use the analytic theoretical age accumulation above and exact common reference at future births. Use one coupled conservative candidate/commit and a distinct native identity; do not silently substitute this law into end-rate S3P00004.',
        root_gate='Eliminate one water stock with the integrated boundary ledger. Prove/exclude all selected event-duration roots including shrinking-support interval; frozen normalized-time native samples and fixed material nodes may simplify the static-growth proof. An ordinary sampled numeric root is not a global event proof.',
        cost_gate='Count actual material and native evaluations including nested birth-reference calls. Work<=20000, numerical iterations64, interval boxes256, each selected route<=20seconds. Exact history dependence must not become an unbounded recursive native payload or an uncounted oracle.',
        qualification_gate='Independent functional/flux comparison, retained path defects/time/wall controls, separate stocks, genuine refusal/rollback/direct retry and cold native continuation O0/O2. Preserve accepted old end-rate evidence as a negative accuracy control. No field period or canonical admission until broader physics gates.',
        next='Implement the minimal selected static-growth common-reference functional and explicit self-contained native state first; qualify reconstruction and nonlinear birth maps under existing budgets before solving or accepting a new integrated event.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_ACTIVE_REFERENCE_BIRTH_MAP_CONTRACT.json'
    output.write_text(json.dumps(contract,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(raw.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(raw).as_posix(),p)
    for name in ('audit_science03_active_reference_path_defect.py','seal_science03_active_reference_birth_map.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=json.loads((RECORD/'SCIENCE03_ACTIVE_REFERENCE_PATH_DEFECT_PRESERVATION.json').read_text())
    assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ACTIVE_REFERENCE_BIRTH_MAP_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ACTIVE_REFERENCE_BIRTH_MAP_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['science03']['active_reference_birth_map_contract']=output.name
    status['science03']['active_reference_birth_map_preservation']='SCIENCE03_ACTIVE_REFERENCE_BIRTH_MAP_PRESERVATION.json'
    status['next_action']=contract['next']+' Existing production physics, all budgets and wider admission gates remain unchanged.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(contract['evidence']));print(json.dumps(receipt))


if __name__=='__main__':run()
