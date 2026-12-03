"""Official integration, full-support discriminator, independent scalar oracle and native regressions."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-runtime'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stdout'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in Path(folder).rglob('*.bin')}
def run():
    integration=load(RAW/'integration.json')
    for r in integration['sources']:assert sha(REPO/r['source'])==r['integrated_sha256']==r['qualified_sha256']
    helper=(REPO/'tests/macro_complete01/science03_refinement21_cut_enclosure.inc').read_text()
    assert helper in (REPO/integration['sources'][0]['source']).read_text()
    profiles={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-dependency-build.json'));assert build['complete'] and build['public_module_bytes_exact'] and len(build['objects'])==198
        assert build['inherited_fresh_source_closure']==198 and build['newly_compiled_bodies']==3
        for e in build['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        g=load(ROOT/'young-cut-guards'/(opt+'-result.json'));negative=load(ROOT/'young-cut-guards'/(opt+'-negative-result.json'))
        guards=rows(g['trial'],'YOUNG_CUT_GUARD');old=rows(negative['trial'],'YOUNG_CUT_GUARD')
        assert len(guards)==24 and len(old)==20 and old[-1][1:4]==['20','T','F'] and negative['expected_full_support_diagnostic_failure']
        positive=[1,20,21,22,23,24];assert [int(l[1]) for l in guards if l[2]=='T']==positive
        assert [int(l[1]) for l in guards if l[3]=='T']==[1,20,23]
        assert all(float(l[4])==float(l[5])==0 for l in guards if int(l[1]) not in positive)
        assert guards[12][-2:]==['513','2']
        boundary=[]
        with localcontext() as c:
            c.prec=100;B=lambda x:D.from_float(float(x));eps=D(2)**-52
            for l in rows(g['trial'],'YOUNG_CUT_BOUNDARY'):
                ident=int(l[1]);M,dt,Dcoef,A,d,alpha,base,speed,T,Ecache=map(B,l[2:]);now=B('1.0000050067901611')
                E=max(D('8e-15'),Ecache)+2*M*8*eps*max(D(1),abs(now))+256*eps*(abs(T)+D('8e-15'))
                phi=A*(d-E)**alpha;darcy=2*dt.sqrt()*Dcoef*(base+speed*dt)
                gap=phi-darcy*(1+4096*eps)-D('2e-20');expected=gap>0
                assert expected==(guards[ident-1][3]=='T')
                assert dt*B(guards[ident-1][5])<D('2e-15')
                boundary.append(dict(case=ident,strict_full_support_gap=str(gap),full_support=expected))
        native={};inventories={}
        for folder,priorfolder in (('reference','bounded-policy-reference'),('trajectory','bounded-policy-trajectory'),
            ('recovery','bounded-policy-recovery'),('refusal26','old-enclosure-refusal26-retry')):
            r=load(ROOT/('bounded-runtime-'+folder)/(opt+'-result.json'));p=load(ROOT/priorfolder/(opt+'-result.json'))
            assert tree(r['folder'])==tree(p['folder']),folder
            assert all(t['seconds']<20 and not t.get('timed_out') for t in r['runs'].values())
            native[folder]=tree(r['folder']);inventories[folder]=inventory(list(r['runs'].values()))
        control=load(ROOT/'bounded-runtime-controls'/(opt+'-result.json'));priorcontrol=load(ROOT/'bounded-policy-points'/(opt+'-result.json'))
        assert len(control['cases'])==24
        for key,case in control['cases'].items():
            for option,t in case.items():assert t['seconds']<20 and t['returncode']==0 and t['stdout']==priorcontrol['cases'][key][option]['stdout']
        assert all(t['returncode']==0 and t['seconds']<20 for t in control['policy1_runs'].values())
        source=load(ROOT/'bounded-runtime-recovery'/(opt+'-result.json'));original=load(ROOT/'old-enclosure-diagnostic'/(opt+'-result.json'))
        assert rows(source['runs']['native-write'],'MATERIAL_INTERVAL_DIAGNOSTIC','stderr')[:3]==rows(original['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC','stderr')
        profiles[opt]=dict(guards=guards,boundary_oracle=boundary,native=native,controls_native=tree(control['folder']),inventories=inventories,
            old_negative_full_support=old[-1],helper_sha256=g['helper_sha256'])
    assert profiles['O0']==profiles['O2']
    result=dict(status='OFFICIAL_EXPLICIT_POLICY2_BOUNDS_FULL_SUPPORT_DIAGNOSTIC_GUARDS_NATIVE_RECOVERY_AND_INCUMBENT_CONTROLS_PASS_128_REFUSES26',
        integration=integration,profiles=profiles,
        correction='Actual full-positive component showed original tight-helper flagfalse because outward lowercut is always<R. Replace only full-support diagnostic with strict allpoint amplitude/Darcy inequality including pads/rootresidual. No rates, allowances, bounds, budget or native-layout changes. Original20case negative retained; first fixed run stopped on an incorrect harness assumption that literalcase1was partial. IndependentDecimal100 confirms cases1/20/23strictlyfull and21/22/24partial-or-uncertain. Corrected24guards(6positive18negative) pass O0/O2; original owner words unchanged.',
        ABI='One private diagnostic body recompiled with publicmodulebytesexact to fresh198ABI. Official3sourcebodies byteexact to qualified private bodies,3official compilations+195actual verified unchanged fresh-interface objects; publicmodulebytesexact. Not198freshcompilations in integrationblock.',
        evidence='Every actual reference/recovery/selected128/refusal26nativefile exact to privatequalification, O0/O2exact. Official24APIabsent/false/truevalues/stdout/work and unchangedowners exact to privatecontrols; policy1owncoldnative exact. Original21actual full/half intervaltrace exact to previously independentactualstock ledgers. Originalpolicy0assertion retained andpasses. Selected2accept25/refuse26remains; direct/owncold smaller26retrygenuinelyrefuses20001with exactowner.',
        tool_recovery='Tool host/runtime connection restarted. Authoritative Windowsprocess inspection confirmed referenceworkersgone; persisted own15native/stdout validated before explicitly resuming only missingreference commands. Completed recoveryroutes were read from actual finalrecords and not rerun. No inference of modeltimeout from host observationfailure.',
        next='Diagnose only actual original26paidwork on the now-integrated operator, including immutable versus current-cohort derivative/history preparation. Preserve every final same-state refresh and budget. Complete128time/history, generalprocess/topology/options/grid, canonical reconciliation, originalday65/66/full481/finalcold/independentapplication remainopen.',
        production_changed=True,physics_defaults_caps_tolerances_native_layout_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
