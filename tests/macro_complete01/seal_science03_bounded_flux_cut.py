"""Preserve bounded crossover localization and the next coupled solve contract."""
import hashlib
import json
import math
from decimal import Decimal as D
from pathlib import Path
import subprocess
import zipfile
from run_science03_flux_kink_time import RAW as PREVIOUS,FAST,BOUNDED
from run_science03 import RECORD,sha


def run():
    a,b=[json.loads((BOUNDED/(opt+'-8-both-wall2-result.json')).read_text()) for opt in ('O0','O2')]
    assert a['panels']==b['panels'] and a['work']==b['work']
    previous=json.loads((PREVIOUS/'O2-8-both-wall2-result.json').read_text())
    certificates=[]
    for panel,old_panel in zip(a['panels'],previous['panels']):
        for node,old_node in zip(panel['trace'],old_panel['trace']):
            item=node['rate']['new']['cut_certificate']
            if item:
                cut=D.from_float(math.sqrt(old_node['rate']['new']['cut_age']))
                assert D(item['root'][0])<=cut<=D(item['root'][1])
                certificates.append(item)
    assert len(certificates)==8
    routes=[json.loads(p.read_text()) for root in (FAST,BOUNDED) for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    q=dict(status='SELECTED_BOUNDED_CROSSOVER_FLUX_CONTROL_QUALIFIED_COUPLED_ROOT_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        o0_o2_exact=True,new_wall_interval_cuts=len(certificates),
        certified_locator='Physical source derivative bounds supply a narrow bracket and negative scaled-gap derivative. One outward interval-Newton evaluation encloses the root; the old iterative roots lie in every enclosure.',
        integral_error='For g(u)=u*(Phi-Darcy), the wrong-branch integral between cut and true root is bounded by birth_speed*max|g_prime|*radius^2. Whole-step bound is constrained below one matrix-inventory ULP, rather than solving an unrelated point flux to excessive precision.',
        max_whole_step_cut_error_bound=str(max(D(c['whole_step_error_upper']) for c in certificates)),
        same_split_reference_exchange_difference=abs(a['integrated_exchange']-previous['integrated_exchange']),
        integrated_exchange=a['integrated_exchange'],integrated_boundary=a['integrated_boundary'],
        whole_fixed_path_work=a['work'],work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        limitations=['Only moving new-wall cutoff error is enclosed for the selected frozen-real reference function.',
            'This does not enclose all Gaussian quadrature, initial old-wall root or IEEE/libm errors.',
            'Full-path controls still use the same prescribed physical path; no corrected coupled root or water transaction is claimed.'],
        next='Implement the same cut-aware coupled water candidate with a cheap Darcy algebraic predictor and actual same-state full-flux checks. Use the structural monotonicity contract below and count the entire solve; refuse if it exceeds20k/20seconds. Then native/rollback/retry/continuation and independent cut-aware flux qualification.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert q['same_split_reference_exchange_difference']<2e-15 and q['whole_fixed_path_work']<=20000
    output=RECORD/'SCIENCE03_BOUNDED_FLUX_CUT_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    contract=dict(status='CUT_AWARE_COUPLED_SOLVE_CONTRACT_DERIVED_NOT_IMPLEMENTED',
        context='Same selected original-layer1static/growing first proposal from the supplied own.5prefix. Do not select new field periods or change physical equations.',
        candidate='Use one current endpoint head to obtain native theta and M. Integrate the native boundary flux on its same linear-theta path; eliminate W by that external ledger. Evaluate the corrected old/new pointwise-max exchange with common source32history, spatial crossover splitting and the initial-time event. Both stock residuals must close at that same endpoint.',
        cheap_predictor='Solve the analytic whole-wall Darcy-only integral to obtain a numerical starting pressure and derivative. It is an algebraic predictor within the same owner, never an accepted alternative state/history, blended stock, flux lag or second SWAPruntime.',
        root_iteration='Evaluate actual full flux at the predictor; use its pressure correction and the Darcy derivative for a first update. A second full evaluation gives a full-F secant derivative; check the next actual full-F evaluation against the original residual criteria. All native/source/integration/guard work shares one20kcounter. More iterations remain bounded; never infer acceptance from the predictor or a stale correction.',
        monotonicity_premises='For this selected alpha in[.5,1], rising end pressure raises every linear-path theta and lowers W/new wet width because B decreases. Prefix sources and old birth-reference maps are immutable. New source history is width times Psi(s)=s^(3/2)*sum(w*v^2*S0(theta_old+DeltaTheta*s*(1-v^2))). Require1.5-alpha*DeltaTheta/d_end>0 so Psi rises with s.',
        Phi_derivative='dPsi/d(end theta) is negative, with magnitude increasing in s for alpha<=1: it is proportional to s^(5/2)*sum(w*v^2*(1-v^2)*(d_old-DeltaTheta*s*(1-v^2))^(alpha-1)). Thus the new common-reference difference Psi(s)-Psi(birth) decreases with end theta. Both old/new Sact decrease; the new wall measure also decreases. Their Phi contributions cannot supply a positive pressure derivative.',
        Darcy_derivative='All Darcy geometric derivatives are nonpositive as pressure rises; only the increasing intrinsic E(theta,K) can raise flux. Therefore F_prime>=F_matrix*theta_prime-dt*max(E_prime,0)*G_max, since-B_prime>=0. Bound E_prime and native theta_prime outward over the complete stock-admissible dry-retention head interval. G_max=z_max^2/2-h_old*z_max, and z_max follows the integrated-boundary stock upper bound. Prove this positive or return UNKNOWN.',
        existence_and_scope='Combine the structural bound with actual opposite-sign full-flux evaluations or an independently bounded root bracket. Distinguish continuum monotonicity, frozen quadrature roots and IEEE behavior; no unproved global uniqueness claim. Shape/event conditions must be checked at actual trial states.',
        state='The one published water state must own M,W,head,theta,time,boundary ledger,reference/epoch state and the complete material history; caches remain derived. Native must reconstruct its next step from that state. Do not reset the anchor or replace nonlinear old Tbirth maps with endpoint interpolation.',
        continuation='Before a second step, qualify how committed material sources are evaluated after their own end time. A fixed end-age material rule can retain continuity and avoid moving-age quadrature artifacts, but requires an explicit identity and independent controls; do not silently inherit the first-frame proof.',
        budgets='Whole solve<=20000actual material/native visits,64numerical iterations,256interval boxes,20seconds per selected route. The5713work fixed-path control is evidence about cost, not permission to exceed the whole-proposal budget.',
        production_changed=False,canonical_admission=False,full_macro_goal_achieved=False)
    cp=RECORD/'SCIENCE03_CUT_AWARE_SOLVER_CONTRACT.json';cp.write_text(json.dumps(contract,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for label,root in (('narrow',FAST),('bounded',BOUNDED)):
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+label+'/'+p.relative_to(root).as_posix(),p)
    for name in ('science03_flux_kink_control.py','run_science03_flux_kink_time.py','seal_science03_bounded_flux_cut.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output);add('records/'+cp.name,cp)
    prior=json.loads((RECORD/'SCIENCE03_FLUX_KINK_PRESERVATION.json').read_text());assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_BOUNDED_FLUX_CUT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_BOUNDED_FLUX_CUT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['science03']['bounded_flux_cut_qualification']=output.name
    status['science03']['bounded_flux_cut_preservation']='SCIENCE03_BOUNDED_FLUX_CUT_PRESERVATION.json'
    status['science03']['cut_aware_solver_contract']=cp.name;status['next_action']=q['next']
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','whole_fixed_path_work','max_whole_step_cut_error_bound','same_split_reference_exchange_difference')}));print(json.dumps(receipt))


if __name__=='__main__':run()
