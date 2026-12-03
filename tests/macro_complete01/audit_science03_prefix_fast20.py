"""Bound the shared-prefix optimization by actual native and physical evidence."""
import json
from decimal import Decimal as D
from pathlib import Path
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
from audit_science03_current_reference_integrated20 import files,successful
from audit_science03_time_refine import inventory,endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'prefix-fast20'
def load(p):return json.loads(Path(p).read_text())
def tagged(s,tag):return [l.split() for l in s.splitlines() if l.lstrip().startswith(tag)]
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(ROOT/'current-reference-integrated20'/(opt+'-result.json'))
        assert r['steps']==32 and len(r['runs'])==2
        assert all(t['returncode']==1 and t['seconds']<20 for t in r['runs'])
        f=files(r['folder']);oldf=files(old['folder'])
        for mode in ('write','read'):
            for step in range(1 if mode=='write' else 2,6):
                for suffix in ('.bin','-before.bin','-after.bin'):
                    key=f'{mode}/step{step:03d}'+suffix;assert f[key]==oldf[key],key
            for before in (Path(r['folder'])/mode).glob('step*-before.bin'):
                assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
            assert f[mode+'/refusal-owner.bin']==f['write/step006.bin']
        for step in range(2,7):assert f[f'write/step{step:03d}.bin']==f[f'read/step{step:03d}.bin']
        work=[int(t[1]) for t in tagged(r['runs'][0]['stdout'],'FMR_SOURCE')]
        assert work==[9239,9842,13277,15018,16712,18603,20001]
        rows=inventory(r['runs']);assert len(rows)==33
        normal=load(ROOT/'prefix-fast19'/(opt+'-result.json'));successful(normal['runs'])
        oldnormal=load(ROOT/'current-reference-integrated19'/(opt+'-result.json'))
        assert files(normal['folder'])==files(oldnormal['folder'])
        assert inventory(normal['runs'])==inventory(oldnormal['runs']) and endpoint(normal)==endpoint(oldnormal)
        assert normal['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        controls={}
        for action,key in [('static-cold','raw/grown-interval/legacy-FMR/'),('grown-cold','raw/grown-cold/')]:
            c=load(RAW/action/(opt+'-result.json'));successful(c['runs'])
            base=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',key+opt+'-result.json'))
            controls[action]={k:c[k] for k in ('checkpoint_sha256','direct_sha256','restored_sha256')}
            assert all(c[k]==base[k] for k in controls[action])
        phase=load(RAW/'phase-retry'/(opt+'-result.json'));successful(phase['runs'])
        base=load(ROOT/'current-reference-integrated20/phase-retry'/(opt+'-result.json'))
        assert phase['retry_sha256']==base['retry_sha256']
        active=load(RAW/'active-control'/(opt+'-result.json'));successful([active['native']])
        base=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
        physical=lambda s:[l for l in s.splitlines() if l.lstrip().startswith(('FMR_MATERIAL_PASS','FMR_MATERIAL_STATE','FMR_NATIVE_COEFF','FMR_FRAME','SOURCE_CHECK','FMR_MACRO_FREE_CONTROL_PASS'))]
        assert physical(active['native']['stdout'])==physical(base['native']['stdout'])
        point=load(ROOT/'prefix-fast-points20'/(opt+'-result.json'));successful([point['native']])
        base=load(ROOT/'current-reference-points20'/(opt+'-result.json'))
        assert point['source_checkpoint_sha256']==f['write/step004.bin']
        fields=tagged(point['native']['stdout'],'PAST_POINT_PHYSICS')
        assert fields==tagged(base['native']['stdout'],'PAST_POINT_PHYSICS')
        assert len(fields)==3 and all(len(t)==15 for t in fields)
        assert 'CURRENT_POINT_GLUE_GUARDS_PASS' in point['native']['stdout']
        pointwork=[list(map(int,t[1:])) for t in tagged(point['native']['stdout'],'CURRENT_POINT_WORK')]
        assert pointwork==[[1,129,112,820,700,5625],[2,129,112,700,580,9766],[3,142,120,720,585,14232]]
        retry=load(RAW/'seventh-retry'/(opt+'-result.json'));successful(retry['runs'])
        assert retry['status']=='SEVENTH_WORK_REFUSAL_ROLLBACK_AND_DIRECT_HALF_RETRY_EXACT' and retry['half_retry_accepted']
        assert retry['source_checkpoint_sha256']==f['write/step006.bin']
        for trial in retry['runs']:
            for before in Path(trial['argv'][-1]).glob('step*-before.bin'):
                assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
                assert sha(before)==retry['source_checkpoint_sha256']
            assert tagged(trial['stdout'],'FMR_SOURCE')[-1][1:3]==['17553','12']
        retryrows=inventory(retry['runs']);assert len(retryrows)==6
        profiles[opt]=dict(files=f,work=work,inventory=rows,pointwork=pointwork,physical_fields=fields,
            controls=controls,normal_final_sha256=normal['final_sha256'],phase_retry_sha256=phase['retry_sha256'],
            retry_sha256=retry['retry_sha256'],retry_inventory=retryrows,
            route_seconds=[t['seconds'] for t in r['runs']])
    for key in ('files','work','inventory','pointwork','physical_fields','controls','normal_final_sha256','phase_retry_sha256','retry_sha256','retry_inventory'):
        assert profiles['O0'][key]==profiles['O2'][key],key
    result=dict(status='SHARED_PREFIX_FAST_COUPLING_SIX_ACCEPTS_SEVENTH_TRUE_REFUSAL_ROLLBACK_DIRECT_HALF_AND_CONTROLS_EXACT',profiles=profiles,
        max_inventory_cm=str(max(abs(D(t['inventory_cm'])) for t in profiles['O0']['inventory']+profiles['O0']['retry_inventory'])),
        scope='Original first five complete accepted owners unchanged. Newly completed sixth and seventh refusal, own reader and direct half retry exact O0/O2. Decimal80 inventory independently reconstructed from actual heads, native retention increment, stocks and literal input; no reported balance reused. Three original actual candidate points retain all13 physical fields/source error and actual J. Default-OFF experimental provider only; no scientific state/schema/codec/default change.',
        limitations='No32-step endpoint, temporal/event/history convergence, fresh independent per-cell source oracle for new sixth/retry histories, global floating-point certificate or full application qualification. Original day66 root remains UNKNOWN; canonical composition/full481Andelst/finalcoldstart/independent application remain open.',
        next='Measure new seventh-proposal source work and original native iteration progression before selecting any further optimization. Preserve both fresh same-state/source/mass gates and current history semantics.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['max_inventory_cm'])
if __name__=='__main__':run()
