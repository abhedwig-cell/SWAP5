"""Preserve a pressure/source discriminator and derive the next owner contract."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_arrival_ownership import RAW,PROBE


def run():
    read=lambda p:json.loads(Path(p).read_text())
    r={o:read(RAW/(o+'-result.json')) for o in ('O0','O2')}
    assert r['O0']['native']['stdout']==r['O2']['native']['stdout']
    for v in r.values():
        assert v['status']=='SELECTED_LEFT_RIGHT_OWNERSHIP_DISCRIMINATOR_PASS_HOST_PENDING'
        assert not v['host_event_admitted'] and v['native']['seconds']<20
        for label,digest in v['source_sha256'].items():assert sha(REPO/label)==digest
        assert sha(v['executable'])==v['executable_sha256']
    owners=['src/kernel/mod_kernel_transactions.f90','src/runtime/mod_fmr_serialized_reference_backend.f90',
        'src/runtime/mod_macropore_pooled_material_provider.f90','src/runtime/mod_macropore_single_column_runtime.f90',
        'src/solver/mod_soil_water_solver_contract.f90','src/runtime/mod_macropore_absorption_epoch.f90']
    contract=dict(status='SELECTED_TERMINAL_LEFT_CLOSED_RIGHT_COMPOSITION_CONTRACT_DERIVED_IMPLEMENTATION_PENDING',
        source_checkpoint='f7c48aeceb',source_qualification='SCIENCE03_ARRIVAL_SOURCE_QUALIFICATION.json',
        discriminator=r['O0']['audit'],
        physical_result='At the selected event both matrix cells are saturated. Their instantaneous right pressure constraints have unique positive heads about[.2810288246423913,1.283178705052069]cm. The signed SAT rates are opposite and total zero. The upper dry wall contributes -16*shape*Kh*dry/diameter^2*h even for positive h; omitting it gives the wrong right pressure. This algebraic zero-storage state is distinct from the interval-terminal left heads[0,1.033667131771441].',
        rejected_shortcuts=[
            'Closing absorption before evaluating the interval removes1.8290137930261e-12cm of actual transfer in this discriminator.',
            'Putting the right pressure state back into the previous interval destroys its upper matrix row by7.52016698324365e-7cm; a zero-storage right constraint is not the previous backward-Euler storage equation.',
            'A candidate may not inherit SW_SOLVE_CONVERGED from a manually filled soil_water_solve_result_t. Current backend gates on the actual solver status before assigning candidate physical values.',
            'kernel_sample_endpoint_event explicitly rejects linear solves/nonlinear iterations/HeadCalc/backtracking. The only current FMR command is canopy capacity and explicitly excludes macropores. Do not hide a2x2 pressure solve as arithmetic, precompute it in a command, reuse the canopy command or weaken this generic event guard.'
        ],
        chosen_composition='Compose terminal-left and closed-right INSIDE one typed material interval result, validated by the material runtime and consumed through an explicit backend branch. The kernel still owns its ordinary positive-duration candidate clone, ledger, lineage, revision, commit/discard and native checkpoint. No generic zero-time kernel event change is needed for this first composition. The backend must distinguish an actual ordinary HeadCalc result from a specifically validated material-arrival result; neither status is forged from the other.',
        terminal_left_receipt=[
            'Private construction from immutable accepted matrix/macro state, exact[begin,end] and forcing/config/source identities; arriving node mask and first-event ordering proof. Exact native constitutive increments, positive elapsed time and selected no-overflow/no-recede geometry.',
            'Fresh reconstructed raw left history, finite active left-limit theory, interval exchange and matrix faces, per-cell/macro/global residuals and source error bounds. Preserve actual source identities and charge every material/source/pressure query to the same20000 proposal counter.',
            'Store left heads/theta, integrated transfers and residual diagnostics independently from the eventual right pressure state. Interval external mass and transport traces use this receipt. Reconstruct vertical macro flux from actual stock changes and interval transfer once; never from the right SAT source.'
        ],
        closed_right_receipt=[
            'Close precisely the arriving active epochs with the existing fresh-history closure; preserve physical births, all stocks and closed theory bits. No elapsed time or external transfer.',
            'Solve and independently gate the right instantaneous matrix pressure constraints at the SAME theta_s/macro stock/geometry/forcing. Account the actual algebraic linear solve in diagnostics and proposal budget; it belongs to the material interval composition, not the solve-free endpoint API. Guard positive heads/phase consistency and well-posedness.',
            'The selected all-SAT Youngs2x2 analytic discriminator is not a general matrix service. Implementation must derive the coefficients from the native hydraulic/operator owners, verify the returned pressure with fresh native flux/retention callbacks, and refuse unsupported conditions. Do not hard-code .95/.12 or substitute a guessed callback.',
            'Publish right pressure, unchanged theta/stock and closed history only when both receipts validate. Reject any late pressure/closure/budget failure atomically. No partially closed accepted state.'
        ],
        temporal_and_other_owners='A pressure jump is not a finite right derivative over the preceding interval. Do not feed(right_head-old_head)/dt into the existing temporal history or reuse an ordinary interval tangent. Initial implementation must explicitly refuse unqualified temporal-history/sensitivity/transport/other process profiles, then qualify their truthful event-aware continuation. Full-versus-two-half route comparisons must localize/order the same physical event without pooling work budgets or admitting different event meanings.',
        native_restart='After accepted composition, serialize only the genuine committed right physical state with existing closed history if its codecs already cover it; a prepared receipt is scratch, not a second accepted store. A cold restored right state must execute the identical next step with the same clock, stock, source/window and parameter identities. Never omit a required persistent provenance field merely to avoid a versioned codec change.',
        qualification=[
            'First implement and qualify an unpublishable typed receipt constructor/validator with actual native callbacks in the selected original-soil fixture; independent left/right inventories and callback identities, wrong-state/time/source/phase negative controls.',
            'Then wire an explicit backend material-event branch and trace/temporal guards, preserving the ordinary SW_SOLVE_CONVERGED path unchanged; compile the full shared ABI with O0/O2.',
            'Test genuine late refusal after active source/root/right-pressure work, atomic rollback, smaller direct retry, genuine native commit and separate-process own continuation. Keep20seconds/route,20000actual work,64scalar iterations and256boxes unchanged.',
            'Generalize grown histories and first-arriving-node ordering, positive-head forcing jumps and topology/Ernst/options before field/day66/full-application admission.'
        ],
        observed_source_owner_hashes={p:sha(REPO/p) for p in owners},
        implemented=False,qualified=False,host_event_admitted=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    out=RECORD/'SCIENCE03_ARRIVAL_OWNERSHIP_CONTRACT.json';out.write_text(json.dumps(contract,indent=2)+'\n')
    artifacts={}
    for p in RAW.iterdir():
        if p.is_file():artifacts['raw/'+p.name]=p
    for opt,v in r.items():artifacts['native/'+opt+'.exe']=Path(v['executable'])
    labels=set(owners)|set(r['O0']['source_sha256'])
    labels.add(Path(__file__).relative_to(REPO).as_posix())
    for label in labels:artifacts['source/'+label]=REPO/label
    artifacts['records/'+out.name]=out
    archive=RECORD/'SCIENCE03_ARRIVAL_OWNERSHIP_EVIDENCE.zip';rows=[];blobs={}
    for label,p in sorted(artifacts.items()):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        rows.append(dict(path=label,bytes=len(data),sha256=digest,member=member));blobs[member]=data
    parent=read(RECORD/'SCIENCE03_ARRIVAL_SOURCE_PRESERVATION.json')
    assert sha(RECORD/parent['archive'])==parent['sha256']
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=rows,required_prior_archives=[parent]),indent=2))
        for name,data in blobs.items():z.writestr(name,data)
    with zipfile.ZipFile(archive) as z:
        for row in rows:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(rows),
        all_logical_members_read_and_hash_verified=True,required_prior_archives=[parent['archive']])
    (RECORD/'SCIENCE03_ARRIVAL_OWNERSHIP_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=read(RECORD/'STATUS.json');status.update(stage=contract['status'],
        current_hypothesis=contract['chosen_composition'],next_action=contract['qualification'][0])
    status['science03'].update(arrival_ownership_contract=out.name,arrival_ownership_preservation='SCIENCE03_ARRIVAL_OWNERSHIP_PRESERVATION.json')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(p))


if __name__=='__main__':run()
