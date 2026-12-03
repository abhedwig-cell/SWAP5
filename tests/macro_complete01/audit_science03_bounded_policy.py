"""Private fresh ABI/dispatch/native qualification and16/32/64history assessment."""
import json,hashlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-policy'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stdout'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in Path(folder).rglob('*.bin')}
def run():
    continuum_body=sealed('SCIENCE03_SATURATED_REMAINDER_EVIDENCE.zip','raw/continuum-envelope.json');continuum=json.loads(continuum_body)
    profiles={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-dependency-build.json'));assert build['complete'] and build['fresh_compilations']==198 and len(build['objects'])==198
        assert all(e['recipe']['returncode']==0 and e['recipe']['seconds']<e['compiler_preparation_timeout_seconds'] for e in build['objects'])
        for e in build['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        ref=load(ROOT/'bounded-policy-reference'/(opt+'-result.json'));old=load(ROOT/'refinement128-runtime-reference'/(opt+'-result.json'))
        one=load(ROOT/'bounded-policy1'/(opt+'-result.json'));points=load(ROOT/'bounded-policy-points'/(opt+'-result.json'))
        recovery=load(ROOT/'bounded-policy-recovery'/(opt+'-result.json'));prior_rec=load(ROOT/'old-enclosure-recovery'/(opt+'-result.json'))
        trajectory=load(ROOT/'bounded-policy-trajectory'/(opt+'-result.json'));prior_tr=load(ROOT/'old-enclosure-trajectory'/(opt+'-result.json'))
        assert tree(recovery['folder'])==tree(prior_rec['folder']) and tree(trajectory['folder'])==tree(prior_tr['folder'])
        assert one['all_incumbent_policy1_native_exact'] and one['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        preserved={}
        for case in ('own15','fmr-original','fmr-write','fmr-read','reference-16-policy0-write','reference-16-policy0-read'):
            a=Path(ref['folder'])/case;b=Path(old['folder'])/case;assert tree(a)==tree(b);preserved[case]=tree(a)
        fixed={};negative_controls=0
        for key,case in points['cases'].items():
            assert case['incumbent']['stdout']==case['absent']['stdout']==case['false']['stdout']
            s=rows(case['incumbent'],'STATIC_SEED_SOURCE_UNIT')[0]
            if s[1]=='F':assert s[1:4]==['F','2','20001'];negative_controls+=1
            else:assert s[1:3]==['T','1'] and int(s[3])<=20000
            assert rows(case['true'],'STATIC_SEED_SOURCE_UNIT')[0][1:3]==['T','1']
            fixed[key]=dict(owner=case['candidate_sha256'],incumbent_source_lines=s,
                incumbent_values=rows(case['incumbent'],'STATIC_SEED_SOURCE_VALUES'),candidate_values=rows(case['true'],'STATIC_SEED_SOURCE_VALUES'))
        assert len(fixed)==24 and negative_controls>0
        with localcontext() as c:
            c.prec=100;B=lambda x:D.from_float(float(x));L,U=map(D,continuum['padded_interval_days']);history={};states={}
            for n,case in ((16,'reference-16-policy2'),(32,'reference-32-policy2'),(64,'prefix64-64-policy2')):
                t=ref['runs'][case+'-write'];previous=old['runs'][case+'-write']
                current={B(l[1]):list(map(B,l[2:])) for l in rows(t,'ARRIVAL_FMR_STATE')}
                before={B(l[1]):list(map(B,l[2:])) for l in rows(previous,'ARRIVAL_FMR_STATE')}
                assert len(current)==len(before)==n and current.keys()==before.keys()
                closed=[l for l in rows(t,'ARRIVAL_FMR_CLOSED') if l[1]=='1'];oldclosed=[l for l in rows(previous,'ARRIVAL_FMR_CLOSED') if l[1]=='1']
                assert closed and all(l[4:6]==closed[0][4:6] for l in closed)
                elapsed=B(closed[0][4])-1;assert elapsed>U
                maxchange=max(abs(v-w) for time in current for v,w in zip(current[time],before[time]))
                history[n]=dict(elapsed=str(elapsed),closure_shift_from_incumbent=str(B(closed[0][4])-B(oldclosed[0][4])),
                    reference_shift_from_incumbent=str(B(closed[0][5])-B(oldclosed[0][5])),max_same_time_state_difference=str(maxchange),
                    distance_above_continuum_upper=str(elapsed-U),final_sha256=ref['cases'][case]['final_sha256'],inventory=inventory([t]))
                states[n]=current
            observed=((D(history[16]['elapsed'])-D(history[32]['elapsed']))/(D(history[32]['elapsed'])-D(history[64]['elapsed']))).ln()/D(2).ln()
        for t in [*ref['runs'].values(),*one['runs'].values(),*recovery['runs'].values(),*trajectory['runs'].values(),*[case[k] for case in points['cases'].values() for k in ('incumbent','absent','false','true')]]:
            assert t['seconds']<20 and not t.get('timed_out')
        profiles[opt]=dict(preserved=preserved,policy1_native=tree(one['folder']),fixed_points=fixed,negative_default_controls=negative_controls,
            recovery_native=tree(recovery['folder']),trajectory_native=tree(trajectory['folder']),selected_history=history,
            three_mesh_observed_order=str(observed),all_reference_native=tree(ref['folder']))
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_EXPLICIT_POLICY2_FRESH198_ABI_DEFAULT0_1_PRESERVED_CANDIDATE_NATIVE_RECOVERY_AND_HISTORY_PASS_128_REFUSES26',profiles=profiles,
        selection='New optional bounded_source_enclosures defaultsfalse in growing source and pooled provider/step; private single-column runtime enables it only for existing explicit ARRIVAL_SOURCE_TWO_SIDED policy2, including known-SAT-boundary charged fallback. No new config/state/codec/default/physical source option; no budget change.',
        ABI='198freshsourcecompilations per O0/O2, including every dependent after optional public arguments/type layout change. All actual source/object/module/compiler identities verified. No cached dependent object reused.',
        controls='Every own15/S7/no-macro/incumbent16policy0direct-coldnative file preserved; new dedicated16policy1control compiled from identical original driver with ONLY its testselectionguardchangedto1, all direct/cold/native files exact to incumbent. Original reference assertion remains intact.24literal sources absent/false exactly incumbent stdout/work/values INCLUDING genuine20001raw source refusals; true exactly qualified private sourcevalues. Initial overstrong assumption all raw incumbentqueries pass was corrected without rerunning saved commands. Initial policy1testdriverrejected unsupported testselection before any modelstep; retained separately.',
        candidate='Fresh selected2own21/recovery/cold22 and selected128accept25/refuse26native trees byteexact to previousprivate. New16/32policy2native endpoints differ from incumbent as explicitlyselected source enclosures predict;64endpointnative exact. All direct/owncold/O0/O2match, stable inventories pass; published row/CP/source-error gates remain original.',
        temporal='Closure/history perturbations measured against incumbent16/32/64and independent continuum bounds.64still outside continuum arrival interval; observed near-first-order differences are not global temporal/history/grid accuracy proof. Original fixturetemporal tolerance1unchanged. Complete128and admission remainopen.',
        next='Qualify remaining tight-young enclosure negative/boundary diagnostics before minimal productionintegration of the explicit policy dispatch and both qualified source bounds, preserving these fresh198ABI and native controls. Then diagnose only actual original26work frontier and complete128history/time; broader scientific migration gates remainopen.',
        continuum_archive_sha256=hashlib.sha256(continuum_body).hexdigest(),production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print('negative_defaults',profiles['O0']['negative_default_controls'],'64abovecontinuum',profiles['O0']['selected_history'][64]['distance_above_continuum_upper'])
if __name__=='__main__':run()
