"""Seal actual continuous-birth native candidate flux, without host adoption."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_growing_exchange import RAW,HERE,COMPONENT,load
from run_science03 import REPO,RECORD,sha


def run():
    values={};routes=[];build_seconds={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'))
        assert sha(build['executable'])==build['executable_sha256'] and sha(build['oracle'])==build['oracle_sha256']
        build_seconds[opt]=build['recipe']['seconds']+build['oracle_recipe']['seconds']
        for key in ('source_sha256','oracle_source_sha256'):
            for path,digest in build[key].items():assert sha(REPO/path)==digest
        for ns in (8,16,32):
            v=load(RAW/(opt+f'-source{ns}-result.json'));values[opt,ns]=v
            assert v['status']=='NATIVE_CONTINUOUS_BIRTH_ACTUAL_FLUX_INDEPENDENT_ORACLE_AND_FRESH_CANDIDATE_RESIDUAL_PASSED'
            assert v['runner_sha256']==sha(HERE/'run_science03_growing_exchange.py')
            assert sha(RAW/(opt+f'-source{ns}-input.txt'))==v['input_sha256']
            for key in ('old_native','current_native'):assert sha(v[key])==v[key+'_sha256']
            assert v['work']<=20000 and v['independent_work']<=20000 and max(v['cut_iterations'],v['independent_cut_iterations'])<=64
            assert v['late_partial_refusal']['cap']+1==v['work']
            assert v['direct_retry_exact'] and v['stale_cached_reference_refused']
            assert max(abs(D(x)) for x in v['values'][-2:])<D('2e-15')
            assert max(abs(D(x)) for x in v['independent_real128'][-2:])<D('2e-15')
            route=load(RAW/(opt+f'-source{ns}-route.json'))
            assert route['returncode']==0 and 0<route['seconds']<20
            assert build_seconds[opt]+route['seconds']<20;routes.append((opt,route))
    for ns in (8,16,32):
        for key in ('values','work','birth_queries','cut_iterations','independent_real128','independent_work'):
            assert values['O0',ns][key]==values['O2',ns][key]
    summary={str(ns):{key:values['O2',ns][key] for key in ('values','value_order','work','birth_queries','cut_iterations',
        'late_partial_refusal','independent_real128','independent_work','actual_rate_reference_error')} for ns in (8,16,32)}
    q=dict(status='NATIVE_CONTINUOUS_BIRTH_FLUX_AND_FRESH_CONSERVATIVE_CANDIDATE_VALIDATION_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_component=str(COMPONENT.relative_to(REPO)).replace('\\','/'),public_procedure='evaluate_growing_history_exchange',
        implementation=['Reads owned raw continuously born material recipes, never substitutes uniform-age patches for them.',
            'Reconstructs current common T and actual nonlinear Tbirth at each queried new contact, using the original selected finite source rule.',
            'Binds candidate water/capacity to the last frame and hydrostatic wet support; theta comes from that same frame. A stale published common T refuses.',
            'For this fixed shared-geometry/growing-support branch, derives an upper source-clock derivative from completed immutable sources and the current nonlinear partial source.',
            'Uses a whole-old-support Darcy margin before eliminating its sorption branch. A positive derivative margin then proves at most one young-contact cut in root age.',
            'Native midpoint/Ridder cut has64iterations maximum. Positive flux quadrature integrates actual nonlinear Phi excess over analytical whole-support Darcy; physical activation and all raw source history remain unchanged.',
            'Reference reconstruction, derivative/source preparation, cut queries and flux queries consume one remaining material/source budget. Unsupported geometry/phase/contact certificates refuse, without a fallback physics substitution.'],
        equation='Rate = D*wet*(macro_head_bottom-matrix_head-wet/2) + birth_front_speed * integral_0^cut [Gamma*Smax*((theta_s-theta+T(now)-T(now-u^2))/(theta_s-theta_r))^alpha - 2*u*D*(macro_head_bottom-matrix_head-wet+birth_front_speed*u^2)] du.',
        same_state_context='Read/hash-bound existing S3H00004 step15 and step16 candidates from the selected16step common-endpoint histories, source orders8/16/32. Current head/theta, macro water, raw sources, exact boundary/inflow ledger increments and previous stocks remain those original retained candidates. No trajectory regenerated.',
        physical_scope='Selected one-cell process, fixedC=.05cm, H=1cm, Fref=.95, nominalP=1, diameter10cm, K=1cm/day, effective Darcy shape1.5 giving bulk coefficient0.12 before moisture reduction. These are the earlier declared process coefficients, not an assertion that the original Andelst field geometry/forcing uses them.',
        operator_scope='Per-domain/node growing surviving unsaturated branch, fixed shared cell capacity during this active epoch, fixed soil/nominal-wall parameters, matrix head<0, and positive whole-old-Darcy and young-cut margins. Moving shared geometry, shrinking/death/phase transitions and unresolved old Phi supports refuse. Native raw common-reference reconstruction itself supports affine geometry, but its complete flux derivative/event handling is not claimed here.',
        fresh_acceptance='New actual nonlinear native flux is used afresh in both matrix and macro water equations of the retained candidate. Coupled amount residuals pass2e-15cm; the separate inventories also pass2e-14cm. This validates the selected supplied candidate, not a new host Newton solve, host commit or full native trajectory.',
        independent_reference='Separate real128 direct nonlinear source-clock sums; independent bracketed secant cut, positive Gauss8/16 flux checks agreeing below1e-24cm/day, and independent water inventories. Same native real64 inputs are promoted exactly; no native cut/Lbound/reference values are supplied to this assessor.',
        O0_O2_all_reported_values_work_and_independent_reference_exact=True,results=summary,
        maximum_native_work=max(v['work'] for v in values.values()),maximum_independent_assessor_work=max(v['independent_work'] for v in values.values()),
        maximum_actual_rate_reference_error=str(max(D(v['actual_rate_reference_error']) for v in values.values())),
        maximum_native_matrix_or_macro_residual_cm=str(max(abs(D(x)) for v in values.values() for x in v['values'][-2:])),
        negative_controls='A late actual material-flux work refusal at cap=direct_work-1 publishes no rate; the entire owned input state remains bitwise exact. Direct retry reproduces rate/reference exactly. Adding0.123 to the cached common T refuses. These are component/candidate controls, not a genuine full host hydraulic-step rollback or production restart qualification.',
        uncertainty='Analytical monotonicity/branch margins are frozen-real arguments evaluated natively; no formal IEEE/libm or all-quadrature proof is claimed. Independent higher-precision checks establish the selected cases. Matrix head/K must still be prepared from the same real Richards candidate in the full runtime.',
        source_work_cap=20000,route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for opt,r in routes),
        maximum_build_plus_route_seconds=max(build_seconds[opt]+r['seconds'] for opt,r in routes),
        work_definition='All actual source/history/point queries of the native flux share20000. Structural readiness and ordinary arithmetic are not source queries. Independent reference work has its own cap and is never pooled into the admitted candidate.',
        runtime_default_behavior_changed=False,full_Richards_provider_wired=False,production_codec_extended=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Carry this actual native source/flux construction into a genuine coupled candidate proposal and commit. Source32 already uses17442of20000 queries for one fresh flux, so a host iteration must not reset that counter on each evaluation. Reuse accepted immutable source information and qualify a bounded error-controlled history/kernel evaluator where needed, before full runtime iteration, event/geometry options, production persistence and original application gates.')
    output=RECORD/'SCIENCE03_GROWING_EXCHANGE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for opt in ('O0','O2'):
        b=load(RAW/(opt+'-build.json'));add('native/'+opt+'/native.exe',b['executable']);add('native/'+opt+'/oracle.exe',b['oracle'])
        for key in ('source_sha256','oracle_source_sha256'):
            for p in b[key]:add('native-source/'+p,REPO/p)
    for name in ('run_science03_growing_exchange.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_HISTORY_REFERENCE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_GROWING_EXCHANGE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_GROWING_EXCHANGE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_growing_exchange_qualification']=output.name
    status['science03']['native_growing_exchange_preservation']=preservation.name
    status['stage']='NATIVE_CONTINUOUS_BIRTH_ACTUAL_FLUX_FRESH_CANDIDATES_QUALIFIED_TRUE_HOST_PROPOSAL_AND_HISTORY_COST_OPEN'
    status['current_hypothesis']='Native code now evaluates actual continuously born nonlinear material flux on retained16step source8/16/32 candidates; current and birth clocks reconstruct from owned raw recipes. O0/O2 exact, independent real128 direct source/cut/flux and both fresh conservative candidate inventories pass. One fresh source32 flux costs17442queries, so true host iteration needs shared-budget reuse/controlled history acceleration. Full geometry/phase/contact options, host solve/commit, production codec and original field gates remain open. Day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit native continuous-birth growing-history domain flux with current/birth reference reconstruction and shared query budget; default runtime remains unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_native_work','maximum_independent_assessor_work','maximum_actual_rate_reference_error','maximum_build_plus_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
