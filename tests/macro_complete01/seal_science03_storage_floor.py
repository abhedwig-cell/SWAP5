"""Preserve source-defined GWL reactions and the capacity-only native decision."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_storage_floor import RAW,HERE
from run_science03 import RECORD,REPO,sha


def load(p):return json.loads(p.read_text())


def run():
    audit=load(RAW/'independent-audit.json')
    assert audit['source_sha256']==sha(HERE/'audit_science03_storage_floor.py')
    assert audit['existing_typed_capacity_limiter_composition_passed']
    builds={opt:load(RAW/(opt+'-build.json')) for opt in ('O0','O2')}
    routes={opt:load(RAW/(opt+'-route.json')) for opt in ('O0','O2')}
    results={opt:load(RAW/(opt+'-result.json')) for opt in ('O0','O2')}
    original=REPO/'reference/swap-4.3.1/source-archives/SWAP.ZIP'
    with zipfile.ZipFile(original) as z:rate=z.read('SWAP/macrorate.f90').decode('utf-8-sig').replace('\r\n','\n')
    for opt,b in builds.items():
        assert b['recipe']['returncode']==0 and sha(b['executable'])==b['executable_sha256']
        assert b['original_archive_sha256']==sha(original)
        assert 0<routes[opt]['seconds']<20 and routes[opt]['returncode']==0
        assert results[opt]['source_sha256']==sha(HERE/'run_science03_storage_floor.py')
        assert results[opt]['probe_sha256']==sha(HERE/'science03_storage_floor_probe.f90')
        for path,digest in b['source_sha256'].items():assert sha(path)==digest
        fragments=load(RAW/(opt+'-original-fragments.json'))
        assert len(fragments)==5 and all(text in rate for text in fragments.values())
    assert load(RAW/'O0-original-fragments.json')==load(RAW/'O2-original-fragments.json')
    for key in ('rows','coupled','upper','typed'):assert results['O0'][key]==results['O2'][key]
    files_to_bind=('src/process/macropore/mod_ppa_wu05a6_top_inflow_limiter.f90',
        'src/runtime/mod_fmr_macropore_configuration.f90','src/runtime/mod_macropore_standard_rate_adapter.f90',
        'src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90')
    config=(REPO/files_to_bind[1]).read_text();adapter=(REPO/files_to_bind[2]).read_text()
    assert 'config%rate_template%limiter%minimum_storage_cm = 0.0_real64*real(potential_bottom_domain,real64)' in config
    assert 'request%limiter%maximum_storage_cm=sum(geometry%volume_domain_cp,dim=2)' in adapter
    canonical=subprocess.check_output(['git','rev-parse','origin/integration/f-ci-canonical'],text=True).strip()
    bindings={}
    for name in files_to_bind:
        local=subprocess.check_output(['git','rev-parse','HEAD:'+name],text=True).strip()
        remote=subprocess.check_output(['git','rev-parse',canonical+':'+name],text=True).strip()
        assert local==remote
        bindings[name]=dict(filesystem_sha256=sha(REPO/name),git_blob=local,canonical_git_blob=remote)
    manual=Path('C:/Users/Veldh012/swap431-contract06-work/sources/manual_0.pdf')
    manual_text=manual.with_name('full_manual.txt');text=manual_text.read_text(encoding='utf-8')
    assert 'Storage Sj is always limited to 0' in text and 'Infiltration occurs if hmp > hmt' in text
    q=dict(status='GWL_REACTION_CLOSURES_SEPARATED_FROM_FINITE_DARCY_NATIVE_CAPACITY_ONLY_COMPONENT_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        original_archive_sha256=sha(original),original_fragments_logically_exact=True,
        manual=dict(pdf_sha256=sha(manual),extracted_text_sha256=sha(manual_text),
            authority='Pinned2017report2780, printedpp99,101,105; equations6.24,6.35,6.36and6.52.',
            comparison='The documented finite local pressure-difference exchange and0<=storage<=actualvolume bounds do not specify a second nonlocal hydrostatic-order reaction on transient matrix pressure fields. The original source adds that reaction explicitly.'),
        source_lower_rule='Wminimum=min(VOLUME_UNDER(mainGWL),Wold), with MB drainage-level adjustment. WhenWold is below that volume and potential net flow is negative, outgoing fluxes are reduced to preventW falling. This is not a requirement thatW must already exceed the GWL volume: it is a one-sided velocity reaction tied toWold.',
        source_upper_rule='With only real-groundwater incoming flow, Wmaximum=VOLUME_UNDER(mainGWL). IfWold already exceeds that volume, the source can suppress all incoming flow while retaining outgoing flow, even with ample room below actual capacity.',
        hydrostatic_limit=dict(
            algebra='If matrixh(z)=GWL-z and poreh(z)=eta-z on wet contact, their difference iseta-GWL everywhere. For an IC domain without rapid drainage, eta<=GWL then forbids positive Darcy outflow naturally; eta>=GWL forbids groundwater Darcy inflow naturally.',
            inference='The extra bounds reproduce a hydrostatic matrix ordering that follows automatically from the local contact law in that special limit. Applying it additionally to nonhydrostatic Richards pressures is a distinct constitutive reaction. This interpretation is inferred from the equations and source comment; historical author intent is not claimed proven.'),
        exact_rational_and_actual_native_audit=audit,
        fixed_native_controls_per_variant=12,coupled_native_controls_per_variant=6,
        actual_existing_typed_capacity_controls_per_variant=8,
        O0_O2_compilation='Original CALCGWL,SATFLOW,VOLUNDR, exact selected IC projection statements, current native typed limiter and fixture are all compiled under the named optimization; O0includes runtime checks.',
        O0_O2_all_reported_values_exact=True,max_native_route_seconds=max(r['seconds'] for r in routes.values()),
        selected_native_route_cap_seconds=20,qualified_native_and_exact_root_iteration_cap=64,
        development_controls_retained=['initial-driver-binding.py','initial-driver-binding-failure.txt','initial-eight-contexts.zip',
            'before-coupled-neumann-certificate.zip','exploratory-exact-precheck.json','failed-zero-first-head-bracket.zip',
            'failed-zero-first-head-bracket-note.txt','before-upper-groundwater-limit.zip','before-existing-typed-limiter-composition.zip'],
        development_limits='An exploratory exact-arithmetic precheck used80bisections and is explicitly not qualification. All admitted native and independent exact coupled root certificates use64. The failed native zero-first-head bracket left the declared all-positive pressure branch; its corrected physical box is independently certified. No original equation or production budget was changed.',
        storage_subdecision=dict(route='B_FOR_STORAGE_AVAILABILITY_IN_THE_EXPERIMENTAL_SUCCESSOR',
            chosen='Finite local Darcy/seepage contact with physical0<=W<=actualcapacity bounds. Do not impose the extra main-GWL lower/upper ordering reaction. This is an explicit model correction relative to the historical source, not a Jacobian repair or a claim of identical original physics.',
            justification='The extra reactions produce a finite dt-independent discrepancy in admissible saturated transient contact states and destroy valid bounded coupled finite-Darcy solutions while ordinary stock constraints are inactive. Hydrostatic ordering alone does not justify imposing them on nonhydrostatic Richards pressures.',
            existing_implementation='The existing typed standard limiter and default FMRconfiguration already use minimum0 and maximum actual domain capacity. Their native composition with the source-derived coupled finite-Darcy controls passes; no duplicate limiter or new production implementation is necessary.',
            transfer_contract='Any physical empty/full-stock reaction acts on the identical accepted internal/external transfer on every affected ledger. Rejected surface input returns through the existing surface receipt. The theoretical sorption counter remains separate from actual water.',
            preserved='Retain the original groundwater/perched classification and critical-air parameter for their defined diagnostic, seepage and interflow roles. Retain finite local pressure laws, real physical storage limits, MB rapid-drainage law and original option availability. Treat changes to this selected storage closure as versioned experimental model identity.',
            rejected=['Treating the GWL reaction as ordinary lack of water whenW>0 andW<capacity.',
                'Trying to remove this finite model discrepancy by more Jacobian terms, backtracking or timestep refinement.',
                'Dropping physical empty/full stock constraints or changing only one side of the water ledger.',
                'Promoting the finite-Darcy state through the old residual or reporting original day66 as solved.']),
        existing_native_source_bindings=bindings,canonical_component_source=canonical,
        full_operator_route='C_UNTIL_DYNAMIC_GEOMETRY_CONTACT_HISTORY_AND_COMPLETE_NATIVE_COMPOSITION_ARE_QUALIFIED',
        changed_production=False,original_model_periods_launched=0,original_day66_root='UNKNOWN',
        canonical_merged=False,canonical_admission=False,full_macro_goal_achieved=False,
        scope_limits=['A declared3cell static saturated benchmark; not the original Andelst trajectory or a full MACRORATE call.',
            'The exact lower/upper exclusion statements concern their declared saturated normal-GWL regime or bounded pressure box. Other original pressure/saturation branches and full day66 remain open.',
            'Component selection does not imply the complete native history, dynamic geometry, topology, long-period or independent application gates pass.',
            'The original projector can conserve its own scaled transfers; this finding distinguishes its model from the documented finite-contact law, not a claim that its every accepted budget leaks water.'],
        next='Reuse the existing capacity-only native limiter. Compose the qualified common-endpoint/material-history primitive with actual water-held-open dynamic geometry and original geometry epochs, retaining fixed matrix coordinates and normalization. Complete the physical operator decision and native ownership in the existing architecture before original day65/66/full applications; do not start another legacy Jacobian campaign.')
    output=RECORD/'SCIENCE03_STORAGE_REACTION_CONTRACT.json';output.write_text(json.dumps(q,indent=2)+'\n')
    manifest=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        manifest.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for opt,b in builds.items():
        add('native/'+opt+'/reference.exe',Path(b['executable']))
        for path in b['source_sha256']:add('build-source/'+opt+'/'+Path(path).name,Path(path))
    for name in ('science03_storage_floor_probe.f90','run_science03_storage_floor.py','audit_science03_storage_floor.py',Path(__file__).name):add('source/'+name,HERE/name)
    for name in files_to_bind:add('existing-native-source/'+Path(name).name,REPO/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ENDPOINT_HISTORY_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_STORAGE_REACTION_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=manifest,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(manifest),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_STORAGE_REACTION_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['storage_reaction_contract']=output.name
    status['science03']['storage_reaction_preservation']='SCIENCE03_STORAGE_REACTION_PRESERVATION.json'
    status['stage']='STORAGE_FINITE_CONTACT_SUBDECISION_B_NATIVE_CAPACITY_COMPONENT_QUALIFIED_GEOMETRY_COMPOSITION_OPEN'
    status['current_hypothesis']='Original main-GWL lower/upper stock bounds are extra hydrostatic-order reactions, distinct from finite local Darcy contact in transient saturated fields. Exact reduced coupled controls and native O0/O2show valid finite-contact solutions destroyed despite inactive physical0..capacity bounds. The experimental successor selects capacity-only availability, already implemented by the existing typed limiter and FMRdefault. Its native composition passes. Full dynamic geometry/history/native operator and field admission remain open; original day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_native_route_seconds','changed_production','original_day66_root')}));print(json.dumps(receipt))


if __name__=='__main__':run()
