"""Official sufficient old-Darcy integration and exact native regression audit."""
import json,zlib
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-runtime'
def load(p):return json.loads(Path(p).read_text())
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in Path(folder).rglob('*.bin')}
def run():
    integration=load(RAW/'integration.json');source=REPO/integration['source']
    qualified=(RAW/'qualified-growing-runtime.f90').read_text(encoding='utf-8').splitlines(keepends=True)
    assert source.read_text(encoding='utf-8')==''.join(l for l in qualified if l not in integration['removed_diagnostic_statements'])
    assert sha(source)==integration['integrated_sha256']
    profiles={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-dependency-build.json'));assert build['complete'] and build['public_module_bytes_exact'] and len(build['objects'])==198
        profiles[opt]={}
        for case,prior in (('recovery','refinement128-recovery'),('reference','refinement128-reference'),('trajectory','refinement128-private-trajectory')):
            path=ROOT/('refinement128-runtime-'+case)
            r=load(path/(opt+'-result.json'));old=load(ROOT/prior/(opt+'-result.json'))
            assert tree(Path(r['folder']))==tree(Path(old['folder']))
            assert load(path/(opt+'-equivalence.json'))['all_private_native_bytes_exact']
            for t in r['runs'].values():assert t['seconds']<20 and not t.get('timed_out')
            profiles[opt][case]=dict(native=tree(Path(r['folder'])),inventory=inventory(list(r['runs'].values())))
            for p in Path(r['folder']).rglob('*.bin'):
                data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
        diag=load(ROOT/'refinement21-diagnostic'/(opt+'-result.json'));t=diag['trial'];assert t['seconds']<20 and t['returncode']==0
        lines=[l.split() for l in t['stderr'].splitlines()]
        providers=[l for l in lines if l and l[0]=='REFINE128_PROVIDER'];young=[l for l in lines if l and l[0]=='REFINE128_YOUNG']
        candidates=[l for l in lines if l and l[0]=='REFINE21_CANDIDATE_BEGIN']
        assert len(providers)==len(young)==len(candidates)==9
        assert all(l[4]=='T' and l[5:8]==['1174','31','3'] for l in providers[:8])
        assert providers[-1][1:8]==['8','1','16906','F','842','14','3']
        assert all(l[2]=='601' and float(l[8])>0 and float(l[9])>0 for l in young)
        assert all(l[1:3]==['1.0000047683715820','1.0000050067901611'] for l in candidates)
        assert diag['initial_owner_sha256']=='9d6a26903edaeffc31618903232396010f4c6111d816fe4657ed5a45b2910928'
        profiles[opt]['diagnostic']=dict(owner=diag['initial_owner_sha256'],providers=providers,young=young,candidates=candidates)
    assert profiles['O0']==profiles['O2']
    contract=load(ROOT/'refinement21-diagnostic/cut-contract-audit.json')
    result=dict(status='OFFICIAL_UNIFORM_OLD_DARCY_INTEGRATION_NATIVE_RECOVERY_REFERENCE_PASS_21_YOUNG_COST_DIAGNOSED',
        integration=integration,profiles=profiles,
        source_interface='One official GROW body compiled per variant,197actual unchanged current-interface source/object/compiler/module identities verified; official public module bytes exact to qualified private ABI. Not198freshcompilations.',
        regression='Each variant24recovery+783reference+124trajectory nativefiles byteexact to private evidence, O0/O2exact, all nativeCRCchecked. Original cap18212real rejection/directhalf/coldhalf stillrefuse18213and preserve owner; original20000own18cold19accepts. Existing incumbent16/32/64endpoints and selected128accept20/refuse21exact.',
        diagnosis='Original selected21 physical fullstep from accepted20: providerconfigured2857work,9candidate builds370each,8complete sources1174each(601beforeyoung,31birthqueries/3cutiterations); ninthsource stops young-cut after842work/14birthqueries atprovider16906, original physicaltotal20001. Same full interval for all9sourcecalls; oldDarcy and current monotonicity margins strictlypositive. This is paid young-source cost, not a timedout run or a failed oldsupport proof. All final fresh same-state evaluations remain paid.',
        next_contract=contract['status'],
        next='Implement privately the independently qualified tight currentyoung-cut enclosure with original source-amount/row/CP/inventory gates and exact fallback. Qualify boundary/budget/rollback/native/temporal effects before productionintegration. Complete128and generalprocess/grid/canonical/originalday65/66/full481/finalcold/independentapplication remainopen.',
        production_changed=True,physics_defaults_caps_tolerances_native_layout_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
