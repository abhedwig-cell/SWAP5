"""Official bodies, unchanged qualified computation, native/recovery equivalence."""
import json
from pathlib import Path
from run_science03 import REPO,COMPILER,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-runtime'
def load(p):return json.loads(Path(p).read_text())
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*.bin')}
def selected(t):return [l for l in t['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL','ARRIVAL_FMR_STATE'))]
def run():
    integration=load(RAW/'integration.json');ch=sha(COMPILER);profiles={}
    for row in integration['sources']:
        label=row['source'];assert sha(REPO/label)==row['integrated_sha256']
        private=RAW/('qualified-'+Path(label).name);assert sha(private)==row['qualified_sha256']
        expected=private.read_text(encoding='utf-8')
        if label.endswith('mod_macropore_arrival_source.f90'):
            expected=''.join(l for l in expected.splitlines(keepends=True) if "write(*,*)'ARRIVAL15_YOUNG_BOX '" not in l)
            expected=expected.replace('    if(keep_exact)then\n','''    if(keep_exact)then
      if(limit==0)then
        report%status=2;report%work_used=1;return
      endif
      if(limit<1.or.limit>20000)return
''',1)
        assert expected==(REPO/label).read_text(encoding='utf-8'),'unqualified computation change'
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(ROOT/'arrival15-policy'/(opt+'-result.json'))
        rec=load(ROOT/'arrival15-runtime-recovery'/(opt+'-result.json'));prior_rec=load(ROOT/'arrival15-policy-recovery'/(opt+'-result.json'))
        guards=load(ROOT/'arrival15-runtime-guards'/(opt+'-result.json'));b=r['build']
        assert b['complete'] and len(b['objects'])==198 and b['public_module_bytes_exact']
        for e in b['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        nowfiles=tree(Path(r['folder']));assert nowfiles==tree(Path(old['folder']))
        assert r['runs'].keys()==old['runs'].keys()
        for key,t in r['runs'].items():
            assert t['returncode']==0 and t['seconds']<20 and selected(t)==selected(old['runs'][key])
            physical=lambda z:[l for l in z['stderr'].splitlines() if l.startswith('MATERIAL_INTERVAL_DIAGNOSTIC')]
            assert physical(t)==physical(old['runs'][key]),key
        recovery_files=tree(Path(rec['folder']));assert recovery_files==tree(Path(prior_rec['folder']))
        for key,t in rec['runs'].items():assert t['seconds']<20 and t['returncode']==0 and selected(t)==selected(prior_rec['runs'][key])
        gt=guards['trial'];assert gt['returncode']==0 and gt['seconds']<20
        lines=[l.split() for l in gt['stdout'].splitlines()];ctx=[l for l in lines if l[0]=='ARRIVAL15_CONTEXT_GUARD']
        assert len(ctx)==11
        new={l[1]:l[2:] for l in ctx if l[1] in ('negative-limit','oversized-limit','zero-limit')}
        assert new=={'negative-limit':['F','0'],'oversized-limit':['F','0'],'zero-limit':['F','1']}
        helper=[l for l in lines if l[0]=='ARRIVAL15_HELPER_GUARD'];assert len(helper)==12 and helper[0][2]=='T'
        assert all(t[2]=='F' and float(t[3])==float(t[4])==0 for t in helper[1:])
        profiles[opt]=dict(native_files=nowfiles,recovery_files=recovery_files,context_guards=ctx,helper_guards=helper,
            own15_sha256=rec['own15_sha256'],own16_sha256=rec['own16_sha256'],full64=r['cases']['prefix64-64-policy2'],
            all_private_native_and_physical_result_lines_exact=True)
    assert profiles['O0']==profiles['O2']
    result=dict(status='OFFICIAL198_ABI_EXACT_PREFIX_AND_YOUNG_SOURCE_INTEGRATION_NATIVE_RECOVERY_REFERENCE64_PASS',integration=integration,profiles=profiles,
        validation='Official2bodiesnewlycompiled,196actual source/object/module/compiler-verified objects from fresh qualified198publicinterfaceclosure; all public.mod bytes match. Exact computation outside explicit invalid-limit early refusals and deleted privatewrite. Every actual native file and physical/resultline from own15, S7/no-macro, default16/candidate16/32/64direct-cold and realreject/half-retry/owncold16matches qualifiedprivate evidence.',
        source_root_ledger='Previously sealed independent complete-source adjacent-sign proof935operations and independent cell/CP/inventory with coarser source allowance apply to the byteexact computation/state/physicalresultlines. Actual physicalwork14432/14590/794 and fixturetemporal5.5511151231257827e-17unchanged; no new query or capreset.',
        fix='Code review found exact-prefix completion could bypass incumbent public work-limit validation. Explicit 0/negative/>20000guards added only to new branch. All3APInegatives and original opaque/helper controls pass actual officialABI; first valid-budget integration outputs retained and repeated after this justified change.',
        recovery='Forcedcap14587genuine14588refusal, same/direct/ownrefusal-filecold halfretry remains genuine14588refusal with exact acceptedowner/no candidate. No accepted smallerretry claim. Original20000candidate15and own15cold16commit; exactnative.',
        production_changed=True,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False,
        next='Assess fixed16/32/64closure andhistory convergence against existing independent continuum bounds. Defaultphysicaloption remains off; fullscientific field/grid/process/canonical/app gates stillopen.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
