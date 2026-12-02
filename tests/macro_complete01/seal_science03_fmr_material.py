"""Preserve actual FMR trial/commit/decoded-restart evidence; no cold-file claim."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_fmr_material import RAW,HERE

def load(p):return json.loads(Path(p).read_text())

def run():
    artifacts={};sources=set();route_seconds=[];residuals=[];backend_build={};native={}
    def artifact(label,path,digest):
        assert sha(path)==digest,(label,path)
        artifacts[label]=Path(path)
    for opt in ('O0','O2'):
        b=load(RAW/(opt+'-dependency-build.json'));assert b['complete'] and len(b['objects'])==184
        for e in b['objects']:
            assert sha(COMPILER)==e['compiler_sha256']
            assert sha(REPO/e['source'])==e['source_sha256'];sources.add(REPO/e['source'])
            assert e['recipe']['returncode']==0
            assert '-'+opt in e['flags'] and '-fno-inline' not in e['flags']
            artifact('objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e['modules'].items():artifact('modules/'+opt+'/'+Path(path).name,path,digest)
            if e['source'].endswith('mod_fmr_serialized_reference_backend.f90'):
                backend_build[opt]=e['recipe']['seconds'];assert backend_build[opt]<60
        r=load(RAW/(opt+'-fmr-result.json'));native[opt]=r
        assert r['native']['returncode']==0 and r['native']['seconds']<20
        output=r['native']['stdout'];assert 'FMR_MACRO_FREE_CONTROL_PASS' in output
        assert 'active aggregate work budget' in output and 'vertical-reconstruction-budget' in output
        assert 'active larger proposal' in output and 'active-candidate-builder' in output
        assert output.count('FMR_TRIAL')==4 and output.count('FMR_SOURCE')==4
        assert 'mismatched operator identity' in output and 'mismatched source rule' in output
        assert 'unselected material route' in output
        counts=[int(line.split()[1]) for line in output.splitlines() if line.strip().startswith('FMR_SOURCE')]
        assert counts==[9271,9271,11430,11430] and max(counts)<=20000
        artifact('native/'+opt+'-fmr.exe',r['executable'],r['executable_sha256'])
        assert sha(RAW/(opt+'-fmr-input.txt'))==r['input_sha256'];route_seconds.append(r['native']['seconds'])
        independent=load(RAW/(opt+'-independent-result.json'));assert len(independent['steps'])==4
        for step in independent['steps']:
            residuals.extend(map(D,step['matrix_residuals_cm']+[step['macro_residual_cm']]))
            for recipe in step['recipes']:assert sha(recipe['path'])==recipe['sha256']
        oracle=load(RAW/(opt+'-oracle-build.json'));assert oracle['recipe']['returncode']==0
        artifact('native/'+opt+'-oracle.exe',oracle['executable'],oracle['executable_sha256'])
        for label,digest in oracle['source_sha256'].items():assert sha(REPO/label)==digest;sources.add(REPO/label)
        negative=load(RAW/(opt+'-negative-old-bound.json'))
        assert negative['native']['returncode']!=0 and negative['native']['seconds']<20
        assert 'EXPECTED_COARSE_OLD_BOUND_REFUSAL' in negative['status']
        route_seconds.append(negative['native']['seconds'])
        artifact('negative/'+opt+'-coarse-bound.exe',negative['executable'],negative['executable_sha256'])
        artifact('negative/'+opt+'-coarse-bound.f90',negative['source'],negative['source_sha256'])
        artifact('negative/'+opt+'-coarse-bound.o',Path(negative['executable']).parent/'negative.o',
            sha(Path(negative['executable']).parent/'negative.o'))
        coeff=load(RAW/(opt+'-typed-coeff.json'));assert coeff['native']['returncode']==0 and len(coeff['rows'])==24
        assert all(all(v==0 for v in row['error']) for row in coeff['rows'])
        artifact('native/'+opt+'-typed-coeff.exe',coeff['executable'],coeff['executable_sha256'])
        for label,digest in coeff['source_sha256'].items():assert sha(REPO/label)==digest;sources.add(REPO/label)
        retained=load(RAW/'retained-regression'/(opt+'-source32-result.json'))
        old=load(RAW.parent/'growing-exchange-native'/(opt+'-source32-result.json'))
        assert all(old[k]==retained[k] for k in ('values','work','birth_queries','cut_iterations','independent_real128'))
        rb=load(RAW/'retained-regression'/(opt+'-build.json'))
        artifact('native/'+opt+'-retained.exe',rb['executable'],rb['executable_sha256'])
        artifact('native/'+opt+'-retained-oracle.exe',rb['oracle'],rb['oracle_sha256'])
        for label,digest in rb['source_sha256'].items():assert sha(REPO/label)==digest;sources.add(REPO/label)
    assert native['O0']['native']['stdout']==native['O2']['native']['stdout']
    assert max(map(abs,residuals))<D('2e-15')
    prior=load(RECORD/'SCIENCE03_RUNTIME_MATERIAL_PRESERVATION.json')
    assert sha(RECORD/prior['archive'])==prior['sha256']
    q=dict(status='EXPERIMENTAL_OWNED_MATERIAL_FMR_TRIAL_COMMIT_AND_DECODED_RESTART_QUALIFIED',
        source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        compiler_sha256=sha(COMPILER),source_order=8,context='Declared two-cell fixed geometry, single pooled domain, original layer1 hydraulic coefficients, wet hydrostatic initial heads[-1.5,-0.5], actual macro stocks[0.02,0.05], F0.95, external lateral input1cm/day, dt2^-20day. Not an original field checkpoint.',
        physical_config='Explicit optional owned-material config binds physical/source-rule IDs and original rate template. FMR policy selection must match allocation. Accepted raw-history time must equal each proposal begin; mismatched state/config is refused before execution. Default operator selection remains off.',
        typed_coefficient_repair='The already-qualified StableSoil cancellation repair is ported to the default typed provider: square(t105-thetaS) replaces its expanded polynomial. The real equation is identical. All eight original layers at heads-0.5,-1,-1.5 give exact paired theta/K/capacity/a/ab against StableSoil, O0/O2.',
        old_support_bound='Cheap old-support Phi bound uses the youngest actual birth interval, not a fictional birth at every proposal begin. If inconclusive, separate inherited initial material and each positive-width surviving birth frame. Constant geometry and nonnegative source weights imply nondecreasing T; each frame uses Tbirth>=T(frame.begin)-reported error and age>=now-frame.end. Fresh native T queries are charged to the same20000 budget. Existing point law, source nodes, residual criteria, stocks and clocks are unchanged. This is a conservative frozen-real/explicit-FP bound, not a formal IEEE proof.',
        native_FMR='Real existing serialized FMR backend runs full/two-half proposals through native Richards and material source. Trial leaves committed authority exact; commit owns raw frames. An unforced larger attempt and late aggregate-budget refusal are followed by an exact direct-smaller comparison. No source reduction or tolerance relaxation.',
        restart_scope='Existing serialization-neutral FMR export/restore preserves full material payload in a fresh kernel registry. A fresh backend follow-up is bit-exact to direct continuation. This is an in-process decoded-record restore, NOT a disk codec, new OS process or cold restart.',
        temporal_scope='Common T in matrix volume units is now a necessary addition to the FMR full/half physical metric. It is not a complete future-history metric; a loose temporal tolerance is deliberate for this ownership discriminator. No time convergence or global temporal admission is claimed.',
        maximum_reported_proposal_work=11430,late_budget_refusal=dict(limit=9270,reported_work=9271,stage='vertical-reconstruction-budget',candidate_published=False),
        maximum_independent_cell_or_macro_residual_cm=str(max(map(abs,residuals))),
        independent_reference='Separate real128 chronological T and pointwise max flux, independent secant root and8/16positive age quadratures, inserted into separately assembled matrix-face and pooled-macro balances for all four committed half steps. Intermediate heads reconstructed from rounded native theta via the frozen wet rational law; explicit scope excludes formal IEEE/libm/all-quadrature certification.',
        O0_O2_all_reported_states_controls_frames_counters_exact=True,macro_free_FMR_hydrostatic_state_exact=True,
        retained_source32_values_17442work_31queries_and_real128_exact=True,
        maximum_selected_native_route_seconds=max(route_seconds),dependency_compilation_seconds=backend_build,
        build_preparation='Fresh184-source serial dependency closure with actual object/module/source/toolchain hashes. Model routes remain hard20seconds. One large O2 backend compiler preparation took about60seconds under its separate60second build bound; earlier20second compiler attempts, including no-inline, failed and are not admitted. Accepted native arithmetic uses plain O2. No sub20second cold-build claim.',
        production_codec_or_cold_restart=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Implement a bounded versioned adapter for the owned raw material and its exact FMR water owner; reject unsupported optional stores rather than discard them. Qualify actual cold process continuation, then phase/drying/multiple-domain/geometry and full-history temporal contracts before original field applications.')
    out=RECORD/'SCIENCE03_FMR_MATERIAL_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,path in artifacts.items():add(label,path)
    for p in sorted(sources):add('native-source/'+p.relative_to(REPO).as_posix(),p)
    for name in ('run_science03_fmr_material.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+out.name,out)
    archive=RECORD/'SCIENCE03_FMR_MATERIAL_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in files:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    preserved=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_FMR_MATERIAL_PRESERVATION.json').write_text(json.dumps(preserved,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['FMR_material_qualification']=out.name
    status['science03']['FMR_material_preservation']='SCIENCE03_FMR_MATERIAL_PRESERVATION.json'
    status['stage']='EXPERIMENTAL_MATERIAL_FMR_TRIAL_COMMIT_AND_DECODED_RESTART_QUALIFIED_COLD_FILE_AND_PHASES_OPEN'
    status['current_hypothesis']='Owned raw material is explicitly selected/configured in the existing FMR owner. Original-soil two-cell full/half trial, true active refusal, late shared-budget rollback/direct retry and decoded-record restore with fresh-backend follow-up pass O0/O2 exactly. Independent real128 four-half-step cell/macro balances pass; original eight-layer typed coefficient repair and retained source32 regression pass. File codec/cold process, complete temporal history norm, phases/topology/geometry and all original application gates remain open. Day66 UNKNOWN; whole scientific RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit FMR owned-material configuration/state/time guards and diagnostic work, decoded restart preservation, typed wet-fit cancellation repair and optional charged per-birth old-support proof refinement; defaults remain off.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_reported_proposal_work','maximum_independent_cell_or_macro_residual_cm','maximum_selected_native_route_seconds')}))
    print(json.dumps(preserved))

if __name__=='__main__':run()
